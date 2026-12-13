use crate::bidding::BiddingState;
use crate::error::DeserializeError;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;

// ── Primitive newtypes ────────────────────────────────────────────────────────

pub type PlayerId = u8; // 0..3
pub type ShipId = u8;
pub type BoosterId = u8;

#[derive(Debug, Clone, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct RoomCode(pub String);

// ── HexCoord (Axial) ──────────────────────────────────────────────────────────

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct HexCoord {
    pub q: i32,
    pub r: i32,
}

impl serde::Serialize for HexCoord {
    fn serialize<S: serde::Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(&format!("{},{}", self.q, self.r))
    }
}

impl<'de> serde::Deserialize<'de> for HexCoord {
    fn deserialize<D: serde::Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        let s = String::deserialize(deserializer)?;
        let mut parts = s.splitn(2, ',');
        let q = parts
            .next()
            .ok_or_else(|| serde::de::Error::custom("HexCoord missing q"))?
            .parse::<i32>()
            .map_err(serde::de::Error::custom)?;
        let r = parts
            .next()
            .ok_or_else(|| serde::de::Error::custom("HexCoord missing r"))?
            .parse::<i32>()
            .map_err(serde::de::Error::custom)?;
        Ok(HexCoord { q, r })
    }
}

/// Serialize a HashMap with its keys in sorted order: the default order is random per process (E600).
pub fn sorted_map<S, K, V>(map: &HashMap<K, V>, serializer: S) -> Result<S::Ok, S::Error>
where
    S: serde::Serializer,
    K: Serialize + Ord,
    V: Serialize,
{
    let mut entries: Vec<(&K, &V)> = map.iter().collect();
    entries.sort_by(|a, b| a.0.cmp(b.0));
    serializer.collect_map(entries)
}

impl HexCoord {
    pub const fn new(q: i32, r: i32) -> Self {
        Self { q, r }
    }

    pub fn s(&self) -> i32 {
        -self.q - self.r
    }

    pub fn distance(&self, other: &HexCoord) -> u32 {
        let dq = (self.q - other.q).unsigned_abs();
        let dr = (self.r - other.r).unsigned_abs();
        let ds = (self.s() - other.s()).unsigned_abs();
        dq.max(dr).max(ds)
    }

    pub fn neighbors(&self) -> [HexCoord; 6] {
        let (q, r) = (self.q, self.r);
        [
            HexCoord::new(q + 1, r),
            HexCoord::new(q - 1, r),
            HexCoord::new(q, r + 1),
            HexCoord::new(q, r - 1),
            HexCoord::new(q + 1, r - 1),
            HexCoord::new(q - 1, r + 1),
        ]
    }

    /// Rotate 60° counter-clockwise around origin
    pub fn rotate_60(&self) -> HexCoord {
        HexCoord::new(-self.r, self.q + self.r)
    }

    pub fn rotate_n(&self, n: u8) -> HexCoord {
        let mut h = *self;
        for _ in 0..(n % 6) {
            h = h.rotate_60();
        }
        h
    }

    pub fn add(&self, other: &HexCoord) -> HexCoord {
        HexCoord::new(self.q + other.q, self.r + other.r)
    }
}

// ── Enums ─────────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum PlanetType {
    Terra,
    Swamp,
    Desert,
    Oxide,
    Titanium,
    Volcanic,
    Ice,
    Transdim,
    Gaia,
    LostPlanet,
    Asteroid,
    ProtoPlanet,
}

impl PlanetType {
    pub fn from_name(s: &str) -> Option<Self> {
        match s {
            "Terra" => Some(Self::Terra),
            "Swamp" => Some(Self::Swamp),
            "Desert" => Some(Self::Desert),
            "Oxide" => Some(Self::Oxide),
            "Titanium" => Some(Self::Titanium),
            "Volcanic" => Some(Self::Volcanic),
            "Ice" => Some(Self::Ice),
            "Transdim" => Some(Self::Transdim),
            "Gaia" => Some(Self::Gaia),
            "LostPlanet" => Some(Self::LostPlanet),
            "Asteroid" => Some(Self::Asteroid),
            "ProtoPlanet" => Some(Self::ProtoPlanet),
            _ => None,
        }
    }
}

/// One of the 4 physical Lost Fleet spaceship boards (expansion rulebook, "Lost Fleet
/// Spaceships"). Distinct from the map hex a spaceship tile sits on — see
/// `BoardState::spaceship_tiles`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub enum SpaceshipId {
    Twilight,
    Rebellion,
    TFMars,
    Eclipse,
}

impl SpaceshipId {
    pub fn all() -> [Self; 4] {
        [Self::Twilight, Self::Rebellion, Self::TFMars, Self::Eclipse]
    }
}

/// Shared state for one Lost Fleet spaceship board: which players have explored it (shuttle
/// slots, in board order — slot 0 is the first explorer) and, for Twilight only, its remaining
/// Artifact pool.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SpaceshipBoard {
    pub id: SpaceshipId,
    /// Shuttle slots in board order; `explorers[i]` is `Some(player)` once slot i is taken.
    /// Power charged for slots after the first explorer is looked up by index
    /// (`spaceship_shuttle_power_charge` in rules/engine.rs).
    pub explorers: Vec<Option<PlayerId>>,
    /// Twilight only: remaining face-up Artifact tokens available to draw via "Examine an
    /// Artifact". Empty for the other 3 ships.
    pub artifact_pool: Vec<ArtifactId>,
    /// The Lost Fleet Standard Tech pile assigned to this spaceship at setup. Twilight has no
    /// pile; the other three ships each receive four copies of one of ids 11-13.
    #[serde(default)]
    pub tech_tiles: Vec<TechTile>,
    /// The ship's own Federation token (expansion p.5, "4) Action: Form a Federation" — one of 4
    /// Lost Fleet-specific tokens seeded at setup, ids 8-11 in `federation_token_kind`), claimable
    /// only by a player who has explored this ship, via `FederationTokenChoice::Spaceship`. `None`
    /// once claimed.
    #[serde(default)]
    pub federation_token: Option<FederationToken>,
}

/// A drawn Lost Fleet Artifact token (expansion Appendix VII). The physical set has 13 tokens
/// total, all confirmed from individual photos (`artifact_effect` in rules/engine.rs).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct ArtifactId(pub u8);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum StructureType {
    Mine,
    TradingStation,
    ResearchLab,
    PlanetaryInstitute,
    Academy(AcademyType),
    Satellite,
    SpaceStation,
}

impl StructureType {
    pub fn power_value(&self) -> u32 {
        match self {
            Self::Mine => 1,
            Self::TradingStation | Self::ResearchLab => 2,
            Self::PlanetaryInstitute | Self::Academy(_) => 3,
            Self::Satellite | Self::SpaceStation => 0,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum AcademyType {
    Science,
    Qic,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum SpaceTileKind {
    Single,
    Outer,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub enum ResearchTrack {
    Terraforming,
    Navigation,
    ArtificialIntelligence,
    GaiaProject,
    Economy,
    Science,
}

impl ResearchTrack {
    pub fn all() -> [ResearchTrack; 6] {
        [
            Self::Terraforming,
            Self::Navigation,
            Self::ArtificialIntelligence,
            Self::GaiaProject,
            Self::Economy,
            Self::Science,
        ]
    }

    /// The `id` string used in `data/research_tracks.toml` (and
    /// `data/factions.toml`'s `starting_track_bonuses`) for this track.
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::Terraforming => "Terraforming",
            Self::Navigation => "Navigation",
            Self::ArtificialIntelligence => "ArtificialIntelligence",
            Self::GaiaProject => "GaiaProject",
            Self::Economy => "Economy",
            Self::Science => "Science",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum ResourceKind {
    Ore,
    Credits,
    Knowledge,
    Qic,
    Power,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum FinalScoringCondition {
    // Base game (6 tiles)
    MostStructuresInFederation, // most structures that are part of federations
    MostBuildings,              // most structures total
    MostPlanetTypes,            // most different planet types colonized
    MostGaiaPlanets,            // most Gaia planets colonized
    MostSectors,                // most standard sectors with at least 1 colonized planet
    MostSatellites,             // most satellites (Ivits: space stations count)
    // Lost Fleet expansion (3 tiles, pool of 9 total)
    MostDeepSpaceSectors,
    MostAsteroids,
    GreatestDistancePiAcademy,
}

// ── FactionId ─────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum FactionId {
    Terrans,
    Lantids,
    Xenos,
    Gleens,
    Taklons,
    Ambas,
    HadschHallas,
    Ivits,
    Geodens,
    BalTaks,
    Firaks,
    Bescods,
    Nevlas,
    Itars,
    // Lost Fleet expansion factions
    Tinkeroids,
    Moweyds,
    SpaceGiants,
    Darkanians,
}

impl FactionId {
    pub fn all() -> Vec<FactionId> {
        vec![
            Self::Terrans,
            Self::Lantids,
            Self::Xenos,
            Self::Gleens,
            Self::Taklons,
            Self::Ambas,
            Self::HadschHallas,
            Self::Ivits,
            Self::Geodens,
            Self::BalTaks,
            Self::Firaks,
            Self::Bescods,
            Self::Nevlas,
            Self::Itars,
            Self::Tinkeroids,
            Self::Moweyds,
            Self::SpaceGiants,
            Self::Darkanians,
        ]
    }

    /// Returns the faction printed on the opposite side of the same faction board.
    ///
    /// The Lost Fleet expansion ships 2 double-sided faction boards for its 4
    /// new factions (rulebook p.2 component list), and every base-game pair in
    /// this crate's data shares one `home_planet` between its two sides
    /// (`gaia-engine/data/factions.toml`). Applying that same rule to the
    /// Lost Fleet appendix (p.13: Tinkeroids/Darkanians both start on an
    /// Asteroid, Moweyds/Space Giants both start on a Protoplanet) gives
    /// Tinkeroids/Darkanians and Moweyds/Space Giants as the two board pairs.
    pub fn other_board_side(self) -> FactionId {
        match self {
            Self::Terrans => Self::Lantids,
            Self::Lantids => Self::Terrans,
            Self::Xenos => Self::Gleens,
            Self::Gleens => Self::Xenos,
            Self::Taklons => Self::Ambas,
            Self::Ambas => Self::Taklons,
            Self::HadschHallas => Self::Ivits,
            Self::Ivits => Self::HadschHallas,
            Self::Geodens => Self::BalTaks,
            Self::BalTaks => Self::Geodens,
            Self::Firaks => Self::Bescods,
            Self::Bescods => Self::Firaks,
            Self::Nevlas => Self::Itars,
            Self::Itars => Self::Nevlas,
            Self::Tinkeroids => Self::Darkanians,
            Self::Darkanians => Self::Tinkeroids,
            Self::Moweyds => Self::SpaceGiants,
            Self::SpaceGiants => Self::Moweyds,
        }
    }
}

// ── Resources ─────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Resources {
    pub ore: u8,
    pub credits: u8,
    pub knowledge: u8,
    pub qic: u8,
    pub power: PowerCycle,
    pub spent_gaia_formers: u8,
}

impl Resources {
    /// Rulebook p.9: "The track ends at 15, so you cannot have more than 15 ore, 15 knowledge,
    /// and 30 credits (15 per token)." QIC and power have no printed cap.
    pub const ORE_CAP: u8 = 15;
    pub const KNOWLEDGE_CAP: u8 = 15;
    pub const CREDITS_CAP: u8 = 30;

    pub fn zero() -> Self {
        Self {
            ore: 0,
            credits: 0,
            knowledge: 0,
            qic: 0,
            power: PowerCycle::zero(),
            spent_gaia_formers: 0,
        }
    }

    /// Every ore gain must funnel through this (never assign `self.ore` directly from a
    /// `saturating_add`/`+=`) so the printed 15-ore track limit is enforced at the single choke
    /// point instead of needing the cap re-applied at each of the many gain call sites.
    pub fn gain_ore(&mut self, amount: u8) {
        self.ore = self.ore.saturating_add(amount).min(Self::ORE_CAP);
    }

    /// See `gain_ore` — same reasoning, 15-knowledge track limit.
    pub fn gain_knowledge(&mut self, amount: u8) {
        self.knowledge = self
            .knowledge
            .saturating_add(amount)
            .min(Self::KNOWLEDGE_CAP);
    }

    /// See `gain_ore` — same reasoning, 30-credits track limit.
    pub fn gain_credits(&mut self, amount: u8) {
        self.credits = self.credits.saturating_add(amount).min(Self::CREDITS_CAP);
    }
}

/// Destination power bowl for the Gaia phase's cycle re-entry (rulebook p.11:
/// power moves to Area I, except the Terrans move it directly to Area II).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PowerBowl {
    Area1,
    Area2,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct PowerCycle {
    pub bowl1: u8,
    pub bowl2: u8,
    pub bowl3: u8,
    pub gaia_bowl: u8,
    pub gaia_forming: u8,
    /// Taklons' distinct Brainstone token. It charges one step like a normal
    /// token, counts as one token for non-spending effects, and spends as
    /// three power from Area III.
    #[serde(default)]
    pub brainstone: Option<BrainstoneLocation>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum BrainstoneLocation {
    Area1,
    Area2,
    Area3,
    Gaia,
}

impl PowerCycle {
    pub fn zero() -> Self {
        Self {
            bowl1: 0,
            bowl2: 0,
            bowl3: 0,
            gaia_bowl: 0,
            gaia_forming: 0,
            brainstone: None,
        }
    }

    pub fn total(&self) -> u8 {
        self.bowl1
            .saturating_add(self.bowl2)
            .saturating_add(self.bowl3)
            .saturating_add(self.gaia_bowl)
            .saturating_add(self.gaia_forming)
            .saturating_add(u8::from(self.brainstone.is_some()))
    }
}

// ── ResourceDelta ─────────────────────────────────────────────────────────────

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ResourceDelta {
    pub ore: i8,
    pub credits: i8,
    pub knowledge: i8,
    pub qic: i8,
}

impl ResourceDelta {
    pub fn zero() -> Self {
        Self {
            ore: 0,
            credits: 0,
            knowledge: 0,
            qic: 0,
        }
    }
}

// ── PlayerState ───────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PlayerState {
    pub player_id: PlayerId,
    pub nickname: String,
    pub faction: Option<FactionId>,
    pub resources: Resources,
    pub structures: Vec<Structure>,
    /// Artifact 8/12 count as mines on a Protoplanet/Asteroid for every scoring and objective
    /// purpose, but have no board coordinate, consume no physical mine, reveal no income space,
    /// and belong to no sector or federation (Lost Fleet Appendix VII).
    #[serde(default)]
    pub artifact_mines: Vec<PlanetType>,
    /// Lost Fleet Artifacts this player has examined. Persistent ownership is needed both for
    /// displaying the physical tokens and for the two Artifacts whose rewards recur as income.
    #[serde(default)]
    pub artifacts: Vec<ArtifactId>,
    pub research_tracks: ResearchTracks,
    pub vp: i32,
    /// VP promised during setup bidding. It remains separate from `vp` until
    /// final scoring, where it is applied as a deduction.
    #[serde(default)]
    pub setup_bid_vp: u32,
    pub passed: bool,
    /// Currently owned round booster. `GameState::boosters` contains only
    /// boosters available to take when passing.
    #[serde(default)]
    pub booster: Option<Booster>,
    pub federation_tokens: Vec<FederationToken>,
    /// Federation tokens flipped from green to gray (rulebook p.14: "You can later flip tokens
    /// from their green side to their gray side to gain an advanced tech tile or advance to the
    /// highest level (level 5) of a research area") — moved here from `federation_tokens` (which
    /// therefore holds only still-green, spendable tokens) when flipped. A flipped token's
    /// reward isn't re-granted or removed; it just can no longer be flipped again.
    #[serde(default)]
    pub gray_federation_tokens: Vec<FederationToken>,
    pub alliance_tiles: Vec<AllianceTile>,
    pub explored_ships: Vec<ShipId>,
    /// Exploration Shuttles not yet deployed to a Lost Fleet spaceship (starts at 3 — this
    /// project is always 4 players, so never the base rulebook's 2-player count of 2).
    /// Deploying one via "Explore a Lost Fleet Spaceship" decrements this permanently.
    #[serde(default)]
    pub exploration_shuttles_available: u8,
    pub gaiaformers_total: u8,
    pub gaiaformers_deployed: u8,
    /// Bal T'aks Gaiaformers converted into QIC remain unavailable in the
    /// Gaia area until the next Gaia phase.
    #[serde(default)]
    pub gaiaformers_in_gaia_area: u8,
    /// Itars institute ability uses (`ItarsGaiaTechChoice`: 4 Gaia-area power tokens for a tech tile) this game —
    /// the teacher's 3-4 uses rule needs it; tiles from buildings or the Rebellion ship are not ability uses.
    /// Always serialized (also 0) so the teacher can tell a new engine's 0 from an old build without the field.
    #[serde(default)]
    pub itars_ability_uses: u8,
    /// Power actions (the 6 shared slots) this player took in the current round; reset at each new round.
    /// Always serialized (also 0) so the teacher can tell a new engine's 0 from an old build without the field.
    #[serde(default)]
    pub power_actions_this_round: u8,
    pub tech_tiles: Vec<TechTile>,
    /// Advanced Tech tiles owned (rulebook p.15: taking one removes it permanently from its
    /// research track's level-4/5 slot in `ResearchBoard.advanced_tech_tiles`).
    #[serde(default)]
    pub advanced_tech_tiles: Vec<AdvancedTechTile>,
    /// Standard Tech tiles physically covered by an Advanced Tech tile taken on top of them
    /// (rulebook p.15: "When you gain an advanced tech tile, place it faceup covering one of
    /// your standard tech tiles. A covered tech tile has no effect."). Still owned (counts for
    /// "no faction can own more than one of the same tech tile" and VP-per-tile-owned effects
    /// like `TFMarsTechBonus`), but excluded from every ongoing effect check.
    #[serde(default)]
    pub covered_tech_tiles: Vec<TechTile>,
    /// Whether this player has used their faction's one-time Planetary
    /// Institute special action (e.g. Space Giants' free tech tile).
    /// Meaningless for factions without such an ability.
    pub pi_ability_used: bool,
    /// Legacy snapshot field, retained for save compatibility. Darkanians now
    /// determine first colonization per sector from the board, not this flag.
    pub first_colonization_bonus_used: bool,
    /// Whether this player has already taken their Academy(Qic) action this
    /// round (rulebook p.15: special action spaces — including Academy(Qic)
    /// — may only be used once per round, tracked by placing an action
    /// token; reset at Clean-up). Meaningless without a built Academy(Qic).
    pub academy_qic_action_used_this_round: bool,
    /// Lost Fleet expansion (`GP_Exp_Rule_EN_V1_Web.pdf` p.10, "7) Special Actions"): the
    /// Gleens' and Space Giants' Exploration Board special action, once per round each
    /// ("You cannot combine this special action with another action" — enforced the same way
    /// as every other main action, by consuming the turn). Meaningless for other factions.
    pub gleens_special_action_used_this_round: bool,
    pub space_giants_special_action_used_this_round: bool,
    /// Whether the special action printed on the player's currently owned round booster has
    /// been used this round. Only boosters with action spaces use the flag; reset during
    /// Clean-up and preserved independently when the player exchanges boosters while passing.
    #[serde(default)]
    pub round_booster_special_action_used_this_round: bool,
    /// Shared once-per-round action-token flag for a faction's base-board
    /// special action (currently Ambas, Firaks, and Bescods). A player can
    /// only belong to one faction, so one flag is sufficient.
    #[serde(default)]
    pub faction_special_action_used_this_round: bool,
    /// Planet types for which Geodens' Planetary Institute bonus is no longer
    /// available. Types colonized before the PI is built are seeded here when
    /// the upgrade occurs, because they never qualify retroactively.
    #[serde(default)]
    pub geodens_rewarded_planet_types: Vec<PlanetType>,
    /// Every hex (colonized planet or satellite) this player has ever committed to a formed
    /// Federation. Rulebook p.14: "Each planet and satellite can be part of only one
    /// federation" — checked against this list before a new `FormFederation` can reuse a hex,
    /// and extended with the new federation's hexes on success. Colonizing a planet directly
    /// adjacent to an existing federation later "enlarges" it for free (rulebook) rather than
    /// requiring a new `FormFederation` submission, so this list only grows via that action.
    #[serde(default)]
    pub federated_hexes: Vec<HexCoord>,
    /// Tinkeroids only: ids (1-6) of Tinkering tiles removed from play after selection. A used
    /// tile is recorded immediately; an unused current tile is recorded during Clean-up.
    #[serde(default)]
    pub tinkeroids_tiles_used: Vec<u8>,
    /// Tinkeroids only: the Tinkering tile chosen for the current round. It remains here until
    /// Clean-up, whether or not its Planetary Institute action was used.
    #[serde(default)]
    pub tinkeroids_selected_tile: Option<u8>,
    /// Tinkeroids/Moweyds only: the three base-game planet types that cost exactly three
    /// terraforming steps, resolved from the shared Terraforming board after faction choice.
    #[serde(default)]
    pub expensive_terraforming_planet_types: Vec<PlanetType>,
    /// Moweyds only: hexes where this player has placed one of their (at most 6) Power Rings via
    /// `GameAction::MoweydsPlacePowerRing`. Each hex in this list adds +2 to that hex's structure
    /// power value for federation power and opponent charge-power purposes (rulebook Appendix I).
    #[serde(default)]
    pub moweyds_power_ring_hexes: Vec<HexCoord>,
    /// Ids of Standard Tech tiles whose "as a special action" ability this player has already
    /// used this round (each owned special-action tile is independently once-per-round — reset
    /// at Clean-up, distinct from `faction_special_action_used_this_round`).
    #[serde(default)]
    pub tech_tile_special_actions_used_this_round: Vec<u8>,
    /// Same as `tech_tile_special_actions_used_this_round`, for Advanced Tech tiles.
    #[serde(default)]
    pub advanced_tech_tile_special_actions_used_this_round: Vec<u8>,
}

impl PlayerState {
    pub fn gaiaformers_available(&self) -> u8 {
        let used = self
            .resources
            .spent_gaia_formers
            .saturating_add(self.gaiaformers_deployed)
            .saturating_add(self.gaiaformers_in_gaia_area);
        self.gaiaformers_total.saturating_sub(used)
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Structure {
    pub hex: HexCoord,
    pub kind: StructureType,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ResearchTracks {
    pub terraforming: u8,
    pub navigation: u8,
    pub ai: u8,
    pub gaia: u8,
    pub economy: u8,
    pub science: u8,
}

impl ResearchTracks {
    pub fn new() -> Self {
        Self {
            terraforming: 0,
            navigation: 0,
            ai: 0,
            gaia: 0,
            economy: 0,
            science: 0,
        }
    }

    pub fn get(&self, track: ResearchTrack) -> u8 {
        match track {
            ResearchTrack::Terraforming => self.terraforming,
            ResearchTrack::Navigation => self.navigation,
            ResearchTrack::ArtificialIntelligence => self.ai,
            ResearchTrack::GaiaProject => self.gaia,
            ResearchTrack::Economy => self.economy,
            ResearchTrack::Science => self.science,
        }
    }

    pub fn increment(&mut self, track: ResearchTrack) {
        let val = match track {
            ResearchTrack::Terraforming => &mut self.terraforming,
            ResearchTrack::Navigation => &mut self.navigation,
            ResearchTrack::ArtificialIntelligence => &mut self.ai,
            ResearchTrack::GaiaProject => &mut self.gaia,
            ResearchTrack::Economy => &mut self.economy,
            ResearchTrack::Science => &mut self.science,
        };
        *val = (*val + 1).min(5);
    }

    /// Sets `track` directly to `level` (capped at 5) — used to seed a
    /// faction's non-zero starting track level, as opposed to `increment`
    /// which advances one step via the in-game Research action.
    pub fn set(&mut self, track: ResearchTrack, level: u8) {
        let val = match track {
            ResearchTrack::Terraforming => &mut self.terraforming,
            ResearchTrack::Navigation => &mut self.navigation,
            ResearchTrack::ArtificialIntelligence => &mut self.ai,
            ResearchTrack::GaiaProject => &mut self.gaia,
            ResearchTrack::Economy => &mut self.economy,
            ResearchTrack::Science => &mut self.science,
        };
        *val = level.min(5);
    }

    pub fn max_level(&self) -> u8 {
        [
            self.terraforming,
            self.navigation,
            self.ai,
            self.gaia,
            self.economy,
            self.science,
        ]
        .iter()
        .copied()
        .max()
        .unwrap_or(0)
    }

    pub fn total(&self) -> u32 {
        [
            self.terraforming,
            self.navigation,
            self.ai,
            self.gaia,
            self.economy,
            self.science,
        ]
        .iter()
        .map(|&v| v as u32)
        .sum()
    }
}

impl Default for ResearchTracks {
    fn default() -> Self {
        Self::new()
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FederationToken(pub u8);

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct AllianceTile {
    pub track: ResearchTrack,
}

// ── BoardState ────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BoardState {
    pub sectors: Vec<Sector>,
    #[serde(serialize_with = "sorted_map")]
    pub hexes: HashMap<HexCoord, Hex>,
    pub lost_planet: Option<HexCoord>,
    /// Where each of the 4 Lost Fleet spaceship tiles sits on the map, placed among the 10
    /// Interspace tile holes per the 4-player variable setup (rulebook p.4-5) — see
    /// `MapEngine::place_interspace_tiles`.
    #[serde(default)]
    #[serde(serialize_with = "sorted_map")]
    pub spaceship_tiles: HashMap<SpaceshipId, HexCoord>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Sector {
    pub id: u8,
    pub rotation: u8,
    pub origin: HexCoord,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Hex {
    pub coord: HexCoord,
    pub planet: Option<Planet>,
    pub space_tile_kind: Option<SpaceTileKind>,
    pub structures: Vec<PlacedStructure>,
    pub satellites: Vec<PlayerId>,
}

impl Hex {
    pub fn is_space_tile(&self) -> bool {
        self.space_tile_kind.is_some()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Planet {
    pub planet_type: PlanetType,
    pub is_gaia_formed: bool,
    pub owner: Option<PlayerId>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PlacedStructure {
    pub owner: PlayerId,
    pub kind: StructureType,
}

// ── Research Board ────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ResearchBoard {
    #[serde(serialize_with = "sorted_map")]
    pub tracks: HashMap<ResearchTrack, TrackState>,
    pub tech_tiles: Vec<TechTile>,
    /// The nine physical Standard Tech pile positions on the Research Board: six beneath the
    /// research areas followed by the three unrestricted spaces along the bottom.
    #[serde(default)]
    pub tech_tile_slots: Vec<Option<TechTile>>,
    pub advanced_tech_tiles: [Option<AdvancedTechTile>; 6],
    /// The random Federation token placed on Terraforming level 5 during setup.
    #[serde(default)]
    pub terraforming_level_5_token: Option<FederationToken>,
    /// Lost Fleet's additional Advanced Tech tile placed on the separate requirement board.
    #[serde(default)]
    pub lost_fleet_advanced_tech_tile: Option<AdvancedTechTile>,
    /// Which side of the Lost Fleet requirement board is face up for this game.
    #[serde(default)]
    pub lost_fleet_advanced_tech_requirement: LostFleetAdvancedTechRequirement,
    pub federation_tokens: Vec<FederationToken>,
    /// Lost Fleet's double-sided overlay covering Economy levels 3 and 4. A side is selected
    /// deterministically from the room seed when the game board is initialized.
    #[serde(default)]
    pub economy_research_tile_side: EconomyResearchTileSide,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
pub enum LostFleetAdvancedTechRequirement {
    #[default]
    #[serde(rename = "exploration-shuttles")]
    ExplorationShuttles,
    #[serde(rename = "25-vp")]
    VictoryPoints,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
pub enum EconomyResearchTileSide {
    #[default]
    Power,
    VictoryPoints,
}

impl ResearchBoard {
    pub fn new() -> Self {
        let tracks = ResearchTrack::all()
            .into_iter()
            .map(|t| (t, TrackState::new()))
            .collect();
        Self {
            tracks,
            tech_tiles: Vec::new(),
            tech_tile_slots: Vec::new(),
            advanced_tech_tiles: [None, None, None, None, None, None],
            terraforming_level_5_token: None,
            lost_fleet_advanced_tech_tile: None,
            lost_fleet_advanced_tech_requirement: LostFleetAdvancedTechRequirement::default(),
            federation_tokens: Vec::new(),
            economy_research_tile_side: EconomyResearchTileSide::default(),
        }
    }
}

impl Default for ResearchBoard {
    fn default() -> Self {
        Self::new()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TrackState {
    #[serde(serialize_with = "sorted_map")]
    pub player_levels: HashMap<PlayerId, u8>,
    pub alliance_taken: [Option<PlayerId>; 3],
}

impl TrackState {
    pub fn new() -> Self {
        Self {
            player_levels: HashMap::new(),
            alliance_taken: [None, None, None],
        }
    }
}

impl Default for TrackState {
    fn default() -> Self {
        Self::new()
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct TechTile(pub u8);

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct AdvancedTechTile(pub u8);

// ── Final Scoring ─────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FinalScoringTile {
    /// Stable asset id. The physical/TTS set uses ids 1-6 and 8-10.
    #[serde(default)]
    pub id: u8,
    pub condition: FinalScoringCondition,
    pub vp_1st: u8,
    pub vp_2nd: u8,
    pub vp_3rd: u8,
}

impl FinalScoringTile {
    pub const IDS: [u8; 9] = [1, 2, 3, 4, 5, 6, 8, 9, 10];

    pub fn from_id(id: u8) -> Self {
        let condition = match id {
            1 => FinalScoringCondition::MostGaiaPlanets,
            2 => FinalScoringCondition::MostDeepSpaceSectors,
            3 => FinalScoringCondition::MostStructuresInFederation,
            4 => FinalScoringCondition::MostPlanetTypes,
            5 => FinalScoringCondition::MostBuildings,
            6 => FinalScoringCondition::MostAsteroids,
            8 => FinalScoringCondition::MostSectors,
            9 => FinalScoringCondition::GreatestDistancePiAcademy,
            10 => FinalScoringCondition::MostSatellites,
            _ => FinalScoringCondition::MostBuildings,
        };
        Self {
            id,
            condition,
            vp_1st: 18,
            vp_2nd: 12,
            vp_3rd: 6,
        }
    }

    pub fn all() -> Vec<Self> {
        Self::IDS.into_iter().map(Self::from_id).collect()
    }
}

// ── Booster ───────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Booster(pub u8);

// ── Phase enums ───────────────────────────────────────────────────────────────

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum GamePhase {
    Setup(SetupPhase),
    GaiaPhase,
    IncomePhase,
    GaiaformingPhase,
    ActionPhase {
        active_player: usize,
    },
    /// Navigation level 5 pauses whatever flow produced the research advance until that player
    /// places the Lost Planet. `resume_phase` preserves ordinary turns as well as rarer free
    /// research advances made during Gaia or another pending decision.
    LostPlanetPlacementPending {
        player: PlayerId,
        resume_phase: Box<GamePhase>,
    },
    /// Opponents may charge through a newly placed Lost Planet as normal. This separate pending
    /// variant can resume any phase (including an earlier charge queue), unlike the ordinary
    /// Action-Phase-only `ChargePowerPending` representation.
    LostPlanetChargePowerPending {
        queue: Vec<PendingCharge>,
        resume_phase: Box<GamePhase>,
    },
    /// Rulebook p.16-17, "Passive Action: Charge Power" — `ActionPhase` is
    /// paused right after a Build/Upgrade while eligible opponents decide
    /// whether to charge power. The queue is in clockwise order, but any
    /// queued player may submit `GameAction::ChargePower` (an offer depends
    /// only on that player's own bowls and VP); `queue.front()` is the one a
    /// sequential driver (`RuleEngine::decision_player`) asks next. `resume`
    /// is `Some(active_player)` to reopen `ActionPhase`, or `None` if every
    /// other player had already passed (so the round ends once the queue
    /// drains).
    ChargePowerPending {
        queue: Vec<PendingCharge>,
        resume_active_player: Option<usize>,
    },
    /// Income phase pause: a player whose faction gets both a
    /// PlanetaryInstitute power charge and a per-round bonus power token
    /// must choose which happens first, since the fresh token can itself
    /// get swept up in the charge (bowl1→bowl2) if it enters before the
    /// charge is applied. Entries may be resolved in any order (each is an
    /// independent per-player decision, not reactive to another player's
    /// action). The round finishes (round increments, `ActionPhase` reopens)
    /// once the queue drains.
    IncomeOrderPending {
        queue: Vec<PendingIncomeOrder>,
        round: u8,
    },
    /// Gaia phase pause for the Terrans' and Itars' Planetary Institute
    /// abilities. The player at the front may resolve their optional ability
    /// any number of times, then submits `FinishGaiaDecision`; any remaining
    /// Gaia-area power is moved to that faction's normal destination and the
    /// next queued player decides.
    GaiaDecisionPending {
        queue: Vec<PendingGaiaDecision>,
        round: u8,
    },
    /// Tinkeroids choose one eligible Tinkering tile at the start of every round, after the
    /// automatic Income/Gaia processing and before the first action turn opens.
    TinkeroidsTileSelectionPending {
        player: PlayerId,
        round: u8,
    },
    RoundScoring {
        round: u8,
    },
    FinalScoring,
    /// Terminal phase reached via `RuleEngine::finalize_game` after round 6's `RoundScoring`
    /// completes. Carrying the result here (rather than only broadcasting a one-time
    /// `GameEnded` server message) makes it part of the authoritative, snapshotted `GameState` —
    /// a client that only loads a later snapshot (reconnect, refresh, restart recovery) still
    /// sees the same final scores and winners. `winners` holds every player tied for the
    /// highest `total_vp` (rulebook: ties share the win, there is no tiebreaker).
    Ended {
        final_scores: [(PlayerId, i32); 4],
        winners: Vec<PlayerId>,
    },
}

/// One opponent's opportunity to charge power during `ChargePowerPending`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct PendingCharge {
    pub player: PlayerId,
    pub hex: HexCoord,
    pub max_power: u8,
}

/// One player's PlanetaryInstitute charge-vs-bonus-token ordering decision
/// during `IncomeOrderPending`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct PendingIncomeOrder {
    pub player: PlayerId,
    pub charge_amount: u8,
    pub bonus_tokens: u8,
}

/// Which optional Planetary Institute ability a player may resolve during a
/// `GaiaDecisionPending` pause.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum GaiaDecisionKind {
    TerransPowerConversion,
    ItarsTechTile,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct PendingGaiaDecision {
    pub player: PlayerId,
    pub kind: GaiaDecisionKind,
    /// Power value still available to the optional faction ability. Terrans
    /// consume only this allowance (their tokens still all move to Area II);
    /// Itars discard the corresponding physical Gaia-area tokens too.
    pub remaining_power: u8,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum SetupPhase {
    FactionSelection {
        active_player: PlayerId,
    },
    Bidding {
        active_player: PlayerId,
    },
    BiddingChoice {
        winner: PlayerId,
    },
    StartingStructures {
        active_player: PlayerId,
        placement_index: usize,
        kind: StructureType,
    },
    StartingBoosters {
        active_player: PlayerId,
        selection_index: usize,
    },
    Complete,
}

// ── Faction selection ─────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FactionSelectionState {
    pub available_factions: Vec<FactionId>,
    pub player_order: Vec<PlayerId>,
    pub current_index: usize,
    pub assignments: Vec<FactionAssignment>,
}

impl FactionSelectionState {
    pub fn current_player(&self) -> Option<PlayerId> {
        self.player_order.get(self.current_index).copied()
    }

    pub fn is_complete(&self) -> bool {
        !self.player_order.is_empty() && self.current_index >= self.player_order.len()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FactionAssignment {
    pub player: PlayerId,
    pub faction: FactionId,
}

// ── GameEvent ─────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub enum GameEvent {
    /// Presentation-only boundary for the preceding events from one server action.
    /// `power_action` is the shared power-action space (1–7) a `PowerAction` took: the action's
    /// events carry its effects but not the space, and a client marks the space with it. Absent
    /// for every other action and in logs saved before the field existed.
    ActionLog {
        player: PlayerId,
        action: String,
        event_count: usize,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        power_action: Option<u8>,
    },
    FactionSelected {
        player: PlayerId,
        faction: FactionId,
    },
    BidPlaced {
        player: PlayerId,
        amount: u32,
    },
    BidPassed {
        player: PlayerId,
    },
    BidWon {
        player: PlayerId,
        amount: u32,
        faction: FactionId,
        turn_position: u8,
    },
    ResourceChanged {
        player: PlayerId,
        delta: ResourceDelta,
    },
    /// Per-round income summary retained in the durable event log so clients can show what was
    /// gained instead of only the post-income resource totals. `power_charge` is the printed
    /// charge amount; `power_tokens` counts newly gained tokens placed into power bowls.
    IncomeReceived {
        player: PlayerId,
        round: u8,
        ore: u8,
        credits: u8,
        knowledge: u8,
        qic: u8,
        power_charge: u8,
        power_tokens: u8,
        vp: u8,
    },
    /// Human-readable audit event for a free-action conversion. The
    /// accompanying `ResourceChanged` event remains the numeric state delta.
    FreeActionTaken {
        player: PlayerId,
        kind: String,
        count: u8,
    },
    VpAwarded {
        player: PlayerId,
        amount: i32,
        reason: VpReason,
    },
    StructureBuilt {
        player: PlayerId,
        hex: HexCoord,
        kind: StructureType,
    },
    StructureUpgraded {
        player: PlayerId,
        hex: HexCoord,
        from: StructureType,
        to: StructureType,
    },
    StructuresSwapped {
        player: PlayerId,
        first: HexCoord,
        second: HexCoord,
    },
    SpaceStationPlaced {
        player: PlayerId,
        hex: HexCoord,
    },
    PowerRingPlaced {
        player: PlayerId,
        hex: HexCoord,
    },
    FederationFormed {
        player: PlayerId,
        hexes: Vec<HexCoord>,
        token: FederationToken,
    },
    ResearchAdvanced {
        player: PlayerId,
        track: ResearchTrack,
        level: u8,
    },
    LostPlanetPlaced {
        player: PlayerId,
        hex: HexCoord,
    },
    GaiaFormingStarted {
        player: PlayerId,
        hex: HexCoord,
    },
    GaiaFormingComplete {
        player: PlayerId,
        hex: HexCoord,
    },
    PlayerPassed {
        player: PlayerId,
        booster: Booster,
    },
    BoosterSelected {
        player: PlayerId,
        booster: Booster,
    },
    ShipExplored {
        player: PlayerId,
        ship_id: ShipId,
    },
    AsteroidColonized {
        player: PlayerId,
        hex: HexCoord,
    },
    ProtoPlanetColonized {
        player: PlayerId,
        hex: HexCoord,
    },
    ArtifactExamined {
        player: PlayerId,
        artifact: ArtifactId,
    },
    TechTileGained {
        player: PlayerId,
        tile: TechTile,
    },
    AdvancedTechTileGained {
        player: PlayerId,
        tile: AdvancedTechTile,
    },

    RoundStarted {
        round: u8,
    },
    RoundEnded {
        round: u8,
    },
    GameEnded {
        final_scores: [i32; 4],
    },
    UndoRequested {
        requester: PlayerId,
    },
    UndoRejected {
        requester: PlayerId,
        responder: PlayerId,
    },
    UndoApplied {
        requester: PlayerId,
        free_action_only: bool,
    },
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum VpReason {
    RoundTile { tile_id: u8 },
    RoundBooster { booster_id: u8 },
    FinalTile { tile_id: u8 },
    ResearchTrack { track: ResearchTrack },
    ResourceConversion,
    FactionSpecial,
    GaiaProject,
    ShipExploration,
    AsteroidColony,
    ProtoPlanetColony,
    QicAction,
    FederationToken { token_kind: u8 },
    TechTile { tile_id: u8 },
}

// ── RoundTile ─────────────────────────────────────────────────────────────────

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RoundTile {
    pub id: u8,
    pub condition: RoundCondition,
    pub vp_per_unit: u8,
}

impl RoundTile {
    /// Map a round tile id (1–12) to its condition and VP value.
    /// Each id maps one-to-one to a distinct image asset used by the client.
    pub fn from_id(id: u8) -> Self {
        let (condition, vp_per_unit) = match id {
            1 => (RoundCondition::BuildMine, 2),
            2 => (RoundCondition::TerraformingStep, 2),
            3 => (RoundCondition::BuildMineOnGaia, 4),
            4 => (RoundCondition::UpgradeTradingStation, 3),
            5 => (RoundCondition::FormFederation, 5),
            6 => (RoundCondition::UpgradeLargeBuilding, 5),
            7 => (RoundCondition::BuildMineOnGaia, 3),
            8 => (RoundCondition::UpgradeTradingStation, 4),
            9 => (RoundCondition::ResearchAdvance, 2),
            10 => (RoundCondition::BuildMineOnNewPlanetType, 3),
            11 => (RoundCondition::BuildMineInNewSector, 3),
            12 => (RoundCondition::UpgradeResearchLab, 4),
            _ => (RoundCondition::BuildMine, 0),
        };
        Self {
            id,
            condition,
            vp_per_unit,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum RoundCondition {
    BuildMine,
    TerraformingStep,
    BuildMineOnGaia,
    UpgradeTradingStation,
    UpgradeLargeBuilding,
    ResearchAdvance,
    FormFederation,
    BuildMineOnNewPlanetType,
    BuildMineInNewSector,
    UpgradeResearchLab,
}

// ── Undo checkpoints ─────────────────────────────────────────────────────────

/// Start of the action turn currently in progress. Free-action revisions are
/// stacked so the active player can undo them one at a time without ending or
/// consuming their action turn.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct UndoOpenTurn {
    pub player: PlayerId,
    pub start_revision: u64,
    pub free_action_revisions: Vec<u64>,
}

/// A completed action turn remains requestable until two later action turns
/// have completed. Restoring `start_revision` also restores every intervening
/// state mutation, which is why all other real players must approve.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct UndoCompletedTurn {
    pub player: PlayerId,
    pub start_revision: u64,
    pub completed_revision: u64,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct UndoRequestState {
    pub requester: PlayerId,
    pub target_revision: u64,
    pub required_approvals: Vec<PlayerId>,
    pub approvals: Vec<PlayerId>,
}

#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct UndoState {
    pub open_turn: Option<UndoOpenTurn>,
    pub recent_turns: Vec<UndoCompletedTurn>,
    pub pending_request: Option<UndoRequestState>,
}

// ── GameState ─────────────────────────────────────────────────────────────────

/// The server's note that the other seats of a game are played by its AI teacher. It is kept
/// in the game state only so that it is saved with every snapshot: a room loaded again after a
/// server restart knows from it which seat is the human's and how the AI seats were set up.
/// The rules never read it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct AiGameMark {
    /// The one seat a person plays.
    pub human: PlayerId,
    /// Difficulty chosen when the game was created; `None` = the server's default.
    #[serde(default)]
    pub level: Option<String>,
    /// Teacher version the game is pinned to; `None` = the teacher built into the image.
    #[serde(default)]
    pub teacher: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GameState {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tutorial: Option<crate::tutorial::TutorialState>,
    /// Server-created local test controller; ordinary games never set this field.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub dev_controller: Option<PlayerId>,
    /// Written by the server when it creates a game against AI seats; ordinary games, lab
    /// games and games saved before this field existed have none.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ai_game: Option<AiGameMark>,
    pub room_code: RoomCode,
    pub created_at: u64,
    pub version: u64,

    pub round: u8,
    pub phase: GamePhase,
    pub players: Vec<PlayerState>,

    pub board: BoardState,
    pub round_tiles: [RoundTile; 6],
    pub boosters: Vec<Booster>,
    pub final_scoring_tiles: [FinalScoringTile; 2],
    pub research_board: ResearchBoard,
    /// The seven base-game planet colors in the numbered order shown on the Lost Fleet
    /// Moweyds/Tinkeroids Terraforming board.
    #[serde(default)]
    pub terraforming_color_order: Vec<PlanetType>,
    pub faction_selection: Option<FactionSelectionState>,
    /// Present only when the optional fixed four-player bidding setup is used.
    #[serde(default)]
    pub bidding: Option<BiddingState>,

    pub turn_order: Vec<PlayerId>,
    /// Players in the order they passed during the current round. At the
    /// following round transition this becomes `turn_order`, then is cleared.
    #[serde(default)]
    pub pass_order: Vec<PlayerId>,
    pub current_player: usize,

    /// Durable turn/free-action checkpoints and any room-wide approval request.
    #[serde(default)]
    pub undo_state: UndoState,

    /// Power-action board slot ids (rulebook Appendix III) already taken
    /// this round — shared across all players (whoever takes a slot first
    /// closes it to everyone until Clean-up), unlike
    /// `PlayerState::academy_qic_action_used_this_round`'s per-player
    /// exclusivity. Reset in `finish_round_transition`.
    pub used_power_actions: Vec<u8>,

    /// The 4 Lost Fleet spaceship boards' shared explore/artifact state. Always 4 entries
    /// (this project is always 4 players, so the Rebellion spaceship — normally unused in
    /// 2-player games — is always in play).
    #[serde(default)]
    pub spaceship_boards: Vec<SpaceshipBoard>,

    /// Lost Fleet expansion Appendix II ("New Action Spaces") ids already used this round.
    /// These spaces are shared across all players: the first player covers the space with an
    /// action token, and Clean-up removes that token for the next round. Reset alongside
    /// `used_power_actions` in `finish_round_transition`.
    #[serde(default)]
    pub used_spaceship_actions: Vec<u8>,

    pub event_log: Vec<GameEvent>,
}

impl GameState {
    pub fn serialize(&self) -> serde_json::Value {
        serde_json::to_value(self).unwrap_or(serde_json::Value::Null)
    }

    pub fn deserialize(json: serde_json::Value) -> Result<Self, DeserializeError> {
        serde_json::from_value(json).map_err(DeserializeError::InvalidJson)
    }

    pub fn current_player_id(&self) -> Option<PlayerId> {
        self.turn_order.get(self.current_player).copied()
    }

    pub fn player(&self, id: PlayerId) -> Option<&PlayerState> {
        self.players.iter().find(|p| p.player_id == id)
    }

    pub fn player_mut(&mut self, id: PlayerId) -> Option<&mut PlayerState> {
        self.players.iter_mut().find(|p| p.player_id == id)
    }
}
