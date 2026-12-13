use gaia_engine::error::RuleError;
use gaia_engine::game_state::{
    BoardState, Booster, FactionId, GaiaDecisionKind, GamePhase, Hex, HexCoord, PlacedStructure,
    Planet, PlanetType, ResearchTrack, Sector, Structure, StructureType, TechTile,
};
use gaia_engine::rules::actions::{FreeActionKind, GameAction};
use gaia_engine::test_utils::builders::GameStateBuilder;
use gaia_engine::RuleEngine;
use std::collections::HashMap;

fn empty_board_with_transdim(coord: HexCoord, owner: Option<u8>) -> BoardState {
    let mut hexes = HashMap::new();
    hexes.insert(
        coord,
        Hex {
            coord,
            planet: Some(Planet {
                planet_type: PlanetType::Transdim,
                is_gaia_formed: false,
                owner,
            }),
            space_tile_kind: None,
            structures: vec![],
            satellites: vec![],
        },
    );
    BoardState {
        sectors: vec![Sector {
            id: 1,
            rotation: 0,
            origin: HexCoord::new(0, 0),
        }],
        hexes,
        lost_planet: None,
        spaceship_tiles: HashMap::new(),
    }
}

fn resolve_income_order_if_pending(state: &mut gaia_engine::game_state::GameState) {
    let player = match &state.phase {
        GamePhase::IncomeOrderPending { queue, .. } => queue.first().map(|entry| entry.player),
        _ => None,
    };
    if let Some(player) = player {
        RuleEngine::apply_action(
            state,
            player,
            GameAction::ChooseIncomeOrder { charge_first: true },
        )
        .unwrap_or_else(|error| panic!("income order should resolve: {error}"));
    }
}

#[test]
fn advance_to_next_round_rejects_wrong_phase() {
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_phase(GamePhase::ActionPhase { active_player: 0 })
        .build();
    let result = RuleEngine::advance_to_next_round(&mut state);
    assert!(matches!(result, Err(RuleError::WrongPhase)));
}

#[test]
fn finalize_game_rejects_wrong_phase() {
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_phase(GamePhase::ActionPhase { active_player: 0 })
        .build();
    let result = RuleEngine::finalize_game(&mut state);
    assert!(matches!(result, Err(RuleError::WrongPhase)));
}

#[test]
fn finalize_game_rejects_round_scoring_before_round_six() {
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_phase(GamePhase::RoundScoring { round: 5 })
        .build();
    let result = RuleEngine::finalize_game(&mut state);
    assert!(matches!(result, Err(RuleError::WrongPhase)));
}

#[test]
fn finalize_game_picks_the_single_highest_scorer_as_winner() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| p.vp = 40)
        .with_player_fn(1, |p| p.vp = 55)
        .with_player_fn(2, |p| p.vp = 30)
        .with_player_fn(3, |p| p.vp = 20)
        .with_phase(GamePhase::RoundScoring { round: 6 })
        .build();

    RuleEngine::finalize_game(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let GamePhase::Ended {
        final_scores,
        winners,
    } = &state.phase
    else {
        panic!("expected GamePhase::Ended, got {:?}", state.phase);
    };
    assert_eq!(winners.as_slice(), &[1]);
    assert_eq!(final_scores.len(), 4);
}

#[test]
fn finalize_game_reports_every_tied_top_scorer_as_a_winner() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| p.vp = 50)
        .with_player_fn(1, |p| p.vp = 50)
        .with_player_fn(2, |p| p.vp = 30)
        .with_player_fn(3, |p| p.vp = 10)
        .with_phase(GamePhase::RoundScoring { round: 6 })
        .build();

    RuleEngine::finalize_game(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let GamePhase::Ended { winners, .. } = &state.phase else {
        panic!("expected GamePhase::Ended, got {:?}", state.phase);
    };
    assert_eq!(winners.len(), 2);
    assert!(winners.contains(&0));
    assert!(winners.contains(&1));
}

#[test]
fn finalize_game_is_idempotent_once_already_ended() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| p.vp = 40)
        .with_player_fn(1, |p| p.vp = 55)
        .with_player_fn(2, |p| p.vp = 30)
        .with_player_fn(3, |p| p.vp = 20)
        .with_phase(GamePhase::RoundScoring { round: 6 })
        .build();

    RuleEngine::finalize_game(&mut state).unwrap_or_else(|e| panic!("{e}"));
    let first = state.phase.clone();

    RuleEngine::finalize_game(&mut state).unwrap_or_else(|e| panic!("{e}"));
    assert_eq!(state.phase, first, "re-finalizing should be a no-op");
}

/// Finalizes a two-player game whose seat 0 holds 1 ore and 2 knowledge plus what `setup` adds.
fn finalized_with_leftovers(
    setup: impl FnOnce(&mut gaia_engine::game_state::PlayerState),
) -> (
    gaia_engine::game_state::GameState,
    Vec<gaia_engine::game_state::GameEvent>,
) {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.vp = 40;
            player.passed = true;
            player.resources.credits = 0;
            player.resources.ore = 1;
            player.resources.knowledge = 2;
            player.resources.qic = 0;
            player.resources.power.bowl1 = 0;
            player.resources.power.bowl2 = 0;
            player.resources.power.bowl3 = 0;
            setup(player);
        })
        .with_player_fn(1, |player| player.vp = 10)
        .with_phase(GamePhase::RoundScoring { round: 6 })
        .build();
    let events = RuleEngine::finalize_game(&mut state).unwrap_or_else(|e| panic!("{e}"));
    (state, events)
}

fn final_score(state: &gaia_engine::game_state::GameState, player_id: u8) -> i32 {
    let GamePhase::Ended { final_scores, .. } = &state.phase else {
        panic!("expected GamePhase::Ended, got {:?}", state.phase);
    };
    final_scores
        .iter()
        .find(|(id, _)| *id == player_id)
        .map(|(_, vp)| *vp)
        .unwrap_or_else(|| panic!("score of player {player_id}"))
}

/// Room 98ADBD (owner, 2026-11-23): the game ended with 3 power in Area III and 1 QIC
/// unconverted, 1 resource point instead of 2. The owner's rule: when round 6 is over,
/// everything is converted — also what was charged after the player's own pass.
#[test]
fn finalize_game_converts_leftover_power_and_qic() {
    let (plain, _) = finalized_with_leftovers(|_| {});
    let (state, events) = finalized_with_leftovers(|player| {
        player.resources.qic = 1;
        player.resources.power.bowl1 = 3;
        player.resources.power.bowl3 = 3;
    });

    let resources = &state.player(0).unwrap_or_else(|| panic!("player")).resources;
    assert_eq!(
        (resources.credits, resources.ore, resources.knowledge, resources.qic),
        (3, 2, 2, 0)
    );
    assert_eq!((resources.power.bowl1, resources.power.bowl3), (6, 0));
    // 1 ore + 2 knowledge is 1 point; with 3 credits and 1 more ore it is 7 resources, 2 points.
    assert_eq!(final_score(&state, 0), final_score(&plain, 0) + 1);
    let conversions: Vec<(String, u8)> = events
        .iter()
        .filter_map(|event| match event {
            gaia_engine::game_state::GameEvent::FreeActionTaken {
                player: 0,
                kind,
                count,
            } => Some((kind.clone(), *count)),
            _ => None,
        })
        .collect();
    assert_eq!(
        conversions,
        vec![("PowerToCredit".to_string(), 3), ("QicToOre".to_string(), 1)]
    );
}

#[test]
fn finalize_game_sacrifices_area_two_power_before_converting() {
    let (state, _) = finalized_with_leftovers(|player| {
        player.resources.power.bowl2 = 5;
        player.resources.power.bowl3 = 1;
    });

    let resources = &state.player(0).unwrap_or_else(|| panic!("player")).resources;
    // 5 tokens in Area II: two sacrifices leave 1 there and add 2 to Area III.
    assert_eq!(resources.credits, 3);
    assert_eq!((resources.power.bowl2, resources.power.bowl3), (1, 0));
}

#[test]
fn finalize_game_conversion_stops_at_the_credit_limit() {
    let (state, _) = finalized_with_leftovers(|player| {
        player.resources.credits = 29;
        player.resources.power.bowl3 = 3;
    });

    let resources = &state.player(0).unwrap_or_else(|| panic!("player")).resources;
    assert_eq!((resources.credits, resources.power.bowl3), (30, 2));
}

#[test]
fn finalize_game_converts_the_bal_taks_gaiaformers_through_qic() {
    let (state, _) = finalized_with_leftovers(|player| {
        player.faction = Some(FactionId::BalTaks);
        player.gaiaformers_total = 2;
        player.gaiaformers_deployed = 0;
        player.gaiaformers_in_gaia_area = 0;
        player.resources.spent_gaia_formers = 0;
    });

    let player = state.player(0).unwrap_or_else(|| panic!("player"));
    assert_eq!((player.resources.ore, player.resources.qic), (3, 0));
    assert_eq!(player.gaiaformers_in_gaia_area, 2);
}

#[test]
fn advance_to_next_round_reopens_action_phase_and_increments_round() {
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_player(1)
        .with_round(2)
        .with_phase(GamePhase::RoundScoring { round: 2 })
        .build();
    state.players[0].passed = true;
    state.players[1].passed = true;
    state.used_power_actions = vec![1, 4];
    state.used_spaceship_actions = vec![2, 7];

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    assert_eq!(state.round, 3);
    assert_eq!(state.phase, GamePhase::ActionPhase { active_player: 0 });
    assert!(!state.players[0].passed);
    assert!(!state.players[1].passed);
    assert!(state.used_power_actions.is_empty());
    assert!(state.used_spaceship_actions.is_empty());
}

#[test]
fn power_actions_this_round_counts_per_player_and_resets_at_the_next_round() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| p.resources.power.bowl3 = 10)
        .with_player_fn(1, |p| p.resources.power.bowl3 = 10)
        .with_phase(GamePhase::ActionPhase { active_player: 0 })
        .build();
    assert_eq!(state.players[0].power_actions_this_round, 0);
    RuleEngine::apply_action(&mut state, 0, GameAction::PowerAction { id: 1, coord: None })
        .unwrap_or_else(|e| panic!("{e}"));
    assert_eq!(state.players[0].power_actions_this_round, 1);
    assert_eq!(state.players[1].power_actions_this_round, 0);

    state.players[0].passed = true;
    state.players[1].passed = true;
    state.phase = GamePhase::RoundScoring { round: 1 };
    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));
    assert_eq!(state.players[0].power_actions_this_round, 0);
    assert_eq!(state.players[1].power_actions_this_round, 0);
}

#[test]
fn next_round_turn_order_matches_the_order_players_passed() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| player.booster = Some(Booster(8)))
        .with_player_fn(1, |player| player.booster = Some(Booster(9)))
        .with_player_fn(2, |player| player.booster = Some(Booster(10)))
        .with_round(1)
        .with_phase(GamePhase::ActionPhase { active_player: 1 })
        .build();

    RuleEngine::apply_action(
        &mut state,
        1,
        GameAction::Pass {
            booster_id: Some(1),
        },
    )
    .unwrap_or_else(|error| panic!("player 1 pass should succeed: {error}"));
    RuleEngine::apply_action(
        &mut state,
        2,
        GameAction::Pass {
            booster_id: Some(2),
        },
    )
    .unwrap_or_else(|error| panic!("player 2 pass should succeed: {error}"));
    RuleEngine::apply_action(
        &mut state,
        0,
        GameAction::Pass {
            booster_id: Some(3),
        },
    )
    .unwrap_or_else(|error| panic!("player 0 pass should succeed: {error}"));

    assert_eq!(state.pass_order, vec![1, 2, 0]);
    assert_eq!(state.phase, GamePhase::RoundScoring { round: 1 });

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));

    assert_eq!(state.turn_order, vec![1, 2, 0]);
    assert!(state.pass_order.is_empty());
    assert_eq!(state.phase, GamePhase::ActionPhase { active_player: 0 });
    assert_eq!(state.current_player_id(), Some(1));
}

#[test]
fn gaia_phase_completes_owned_transdim_planets() {
    let coord = HexCoord::new(0, 0);
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_board(empty_board_with_transdim(coord, Some(0)))
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();
    state.players[0].gaiaformers_total = 1;
    state.players[0].gaiaformers_deployed = 1;

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let planet = state
        .board
        .hexes
        .get(&coord)
        .and_then(|h| h.planet.as_ref())
        .unwrap_or_else(|| panic!("planet exists"));
    assert!(planet.is_gaia_formed);
    assert_eq!(state.players[0].gaiaformers_deployed, 1);
    assert_eq!(state.players[0].gaiaformers_available(), 0);
}

#[test]
fn completed_gaia_project_owner_can_build_the_first_mine_on_the_reserved_planet() {
    let coord = HexCoord::new(1, 0);
    let anchor = HexCoord::new(0, 0);
    let mut board = empty_board_with_transdim(coord, Some(0));
    board.hexes.insert(
        anchor,
        Hex {
            coord: anchor,
            planet: Some(Planet {
                planet_type: PlanetType::Terra,
                is_gaia_formed: false,
                owner: Some(0),
            }),
            space_tile_kind: None,
            structures: vec![PlacedStructure {
                owner: 0,
                kind: StructureType::Mine,
            }],
            satellites: vec![],
        },
    );
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.structures = vec![Structure {
                hex: anchor,
                kind: StructureType::Mine,
            }];
            player.resources.ore = 5;
            player.resources.credits = 5;
            player.resources.qic = 2;
            player.gaiaformers_total = 1;
            player.gaiaformers_deployed = 1;
        })
        .with_board(board)
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));
    RuleEngine::apply_action(&mut state, 0, GameAction::Build { coord }).unwrap_or_else(|error| {
        panic!("completed Gaia planet should accept its owner's Mine: {error}")
    });

    assert!(state.players[0]
        .structures
        .iter()
        .any(|structure| structure.hex == coord && structure.kind == StructureType::Mine));
}

#[test]
fn gaia_phase_leaves_unowned_transdim_planets_alone() {
    let coord = HexCoord::new(0, 0);
    let mut state = GameStateBuilder::new()
        .with_player(0)
        .with_board(empty_board_with_transdim(coord, None))
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let planet = state
        .board
        .hexes
        .get(&coord)
        .and_then(|h| h.planet.as_ref())
        .unwrap_or_else(|| panic!("planet exists"));
    assert!(!planet.is_gaia_formed);
}

#[test]
fn gaia_phase_moves_power_to_area_one_by_default() {
    // Xenos: any non-Terrans faction works here, but Xenos specifically has no
    // passive income that would muddy the exact power values below (unlike Lantids).
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Xenos);
            p.resources.power.bowl1 = 0;
            p.resources.power.bowl2 = 0;
            p.resources.power.gaia_forming = 4;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.resources.power.bowl1, 4);
    assert_eq!(player.resources.power.bowl2, 0);
    assert_eq!(player.resources.power.gaia_forming, 0);
}

#[test]
fn gaia_phase_moves_terrans_power_to_area_two() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Terrans);
            p.resources.power.bowl1 = 0;
            p.resources.power.bowl2 = 0;
            p.resources.power.gaia_forming = 4;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.resources.power.bowl1, 0);
    assert_eq!(player.resources.power.bowl2, 4);
}

#[test]
fn income_resolves_before_terrans_planetary_institute_gaia_decision() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Terrans);
            player.structures.push(Structure {
                hex: HexCoord::new(0, 0),
                kind: StructureType::PlanetaryInstitute,
            });
            player.resources.power.gaia_forming = 4;
            // Area I empty: the order of the charge and the bonus token changes
            // the bowls, so the income order is asked (it is skipped otherwise).
            player.resources.power.bowl1 = 0;
            player.resources.power.bowl2 = 5;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));

    assert!(matches!(state.phase, GamePhase::IncomeOrderPending { .. }));
    assert_eq!(state.players[0].resources.power.gaia_forming, 4);

    resolve_income_order_if_pending(&mut state);
    assert!(matches!(
        &state.phase,
        GamePhase::GaiaDecisionPending { queue, round: 1 }
            if queue.first().is_some_and(|entry|
                entry.player == 0
                    && entry.kind == GaiaDecisionKind::TerransPowerConversion
                    && entry.remaining_power == 4)
    ));
}

#[test]
fn terrans_planetary_institute_converts_gaia_power_then_moves_the_remainder_to_area_two() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Terrans);
            player.structures.push(Structure {
                hex: HexCoord::new(0, 0),
                kind: StructureType::PlanetaryInstitute,
            });
            player.resources.ore = 0;
            player.resources.power.bowl2 = 0;
            player.resources.power.gaia_forming = 4;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));
    resolve_income_order_if_pending(&mut state);
    let ore_after_income = state.players[0].resources.ore;
    let bowl2_before_finish = state.players[0].resources.power.bowl2;

    RuleEngine::apply_action(
        &mut state,
        0,
        GameAction::TerransGaiaConversion {
            kind: FreeActionKind::PowerToOre,
            count: 1,
        },
    )
    .unwrap_or_else(|error| panic!("Terrans conversion should succeed: {error}"));

    assert_eq!(state.players[0].resources.ore, ore_after_income + 1);
    assert_eq!(state.players[0].resources.power.gaia_forming, 4);
    assert!(matches!(
        &state.phase,
        GamePhase::GaiaDecisionPending { queue, .. }
            if queue.first().is_some_and(|entry| entry.remaining_power == 1)
    ));
    let reused_value = RuleEngine::apply_action(
        &mut state,
        0,
        GameAction::TerransGaiaConversion {
            kind: FreeActionKind::PowerToOre,
            count: 1,
        },
    );
    assert!(matches!(
        reused_value,
        Err(RuleError::InsufficientResources(
            gaia_engine::game_state::ResourceKind::Power
        ))
    ));

    RuleEngine::apply_action(&mut state, 0, GameAction::FinishGaiaDecision)
        .unwrap_or_else(|error| panic!("Terrans Gaia decision should finish: {error}"));

    assert_eq!(state.players[0].resources.power.gaia_forming, 0);
    assert_eq!(
        state.players[0].resources.power.bowl2,
        bowl2_before_finish + 4
    );
    assert_eq!(state.phase, GamePhase::ActionPhase { active_player: 0 });
    assert_eq!(state.round, 2);
}

#[test]
fn itars_planetary_institute_can_gain_standard_tech_tiles_repeatedly() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Itars);
            player.structures.push(Structure {
                hex: HexCoord::new(0, 0),
                kind: StructureType::PlanetaryInstitute,
            });
            player.resources.power.gaia_forming = 8;
            player.resources.ore = 0;
            player.resources.qic = 0;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));
    resolve_income_order_if_pending(&mut state);
    state.research_board.tech_tile_slots = vec![None; 9];
    state.players[0].resources.ore = 0;
    state.players[0].resources.qic = 0;

    for (tile, track) in [
        (TechTile(4), ResearchTrack::Science),
        (TechTile(2), ResearchTrack::Economy),
    ] {
        RuleEngine::apply_action(
            &mut state,
            0,
            GameAction::ItarsGaiaTechTile {
                tile,
                track,
                bonus_build_coord: None,
            },
        )
        .unwrap_or_else(|error| panic!("Itars Tech tile should succeed: {error}"));
    }

    assert_eq!(state.players[0].resources.power.gaia_forming, 0);
    assert_eq!(state.players[0].tech_tiles, vec![TechTile(4), TechTile(2)]);
    assert_eq!(state.players[0].research_tracks.science, 1);
    assert_eq!(state.players[0].research_tracks.economy, 1);
    assert_eq!(state.players[0].resources.ore, 1);
    assert_eq!(state.players[0].resources.qic, 1);
    assert!(matches!(state.phase, GamePhase::GaiaDecisionPending { .. }));

    RuleEngine::apply_action(&mut state, 0, GameAction::FinishGaiaDecision)
        .unwrap_or_else(|error| panic!("Itars Gaia decision should finish: {error}"));
    assert_eq!(state.phase, GamePhase::ActionPhase { active_player: 0 });
}

#[test]
fn itars_without_planetary_institute_returns_gaia_power_to_area_one() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Itars);
            player.resources.power.bowl1 = 0;
            player.resources.power.gaia_forming = 4;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));

    assert_eq!(state.players[0].resources.power.bowl1, 4);
    assert_eq!(state.players[0].resources.power.gaia_forming, 0);
    assert_eq!(state.phase, GamePhase::ActionPhase { active_player: 0 });
}

#[test]
fn income_phase_grants_current_research_track_level_income() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Lantids);
            p.resources.knowledge = 0;
            p.research_tracks.set(ResearchTrack::Science, 3);
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    // research_tracks.toml: Science level 3 = 3 knowledge, plus the
    // universal ResearchLab base income (1 knowledge/round even with 0 built).
    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.research_tracks.science, 3);
    assert_eq!(player.resources.knowledge, 4);
}

#[test]
fn income_phase_charges_power_from_economy_track() {
    // Xenos: has no passive income that would muddy the exact power values below
    // (unlike Lantids).
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Xenos);
            p.resources.credits = 0;
            p.resources.power.bowl1 = 2;
            p.resources.power.bowl2 = 0;
            p.research_tracks.set(ResearchTrack::Economy, 1);
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    let events = RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    // research_tracks.toml: Economy level 1 = 2 credits, charge 1 power.
    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.resources.credits, 2);
    assert_eq!(player.resources.power.bowl1, 1);
    assert_eq!(player.resources.power.bowl2, 1);
    assert!(events.iter().any(|event| matches!(
        event,
        gaia_engine::game_state::GameEvent::IncomeReceived {
            player: 0,
            round: 2,
            credits: 2,
            power_charge: 1,
            ..
        }
    )));
}

#[test]
fn income_phase_does_not_repeat_immediate_research_rewards() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Xenos);
            player.resources.qic = 0;
            player
                .research_tracks
                .set(ResearchTrack::ArtificialIntelligence, 4);
            player.research_tracks.set(ResearchTrack::Navigation, 3);
            player.research_tracks.set(ResearchTrack::Terraforming, 3);
            player.research_tracks.set(ResearchTrack::GaiaProject, 4);
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(
        player.resources.qic, 0,
        "AI/Navigation rewards are immediate, not income"
    );
}

#[test]
fn level_five_economy_and_science_no_longer_provide_level_four_income() {
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Xenos);
            player.resources.knowledge = 0;
            player.resources.power.bowl1 = 2;
            player.resources.power.bowl2 = 0;
            player.research_tracks.set(ResearchTrack::Economy, 5);
            player.research_tracks.set(ResearchTrack::Science, 5);
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    let events =
        RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(
        player.resources.knowledge, 1,
        "only the faction-board base income remains"
    );
    assert_eq!(player.resources.power.bowl1, 2);
    assert_eq!(player.resources.power.bowl2, 0);
    assert!(events.iter().any(|event| matches!(
        event,
        gaia_engine::game_state::GameEvent::IncomeReceived {
            player: 0,
            round: 2,
            power_charge: 0,
            ..
        }
    )));
}

#[test]
fn lantids_gain_one_power_in_area_one_per_round_lost_fleet_exploration_board() {
    // GP_Exp_Rule_EN_V1_Web.pdf p.6, "Exploration Board": "For the Lantids, there is an
    // adjustment that relates to their income during the game: They gain 1 power in Area I."
    // A fresh bowl1 grant every round, on top of standard income, always enabled in this project.
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Lantids);
            p.resources.power.bowl1 = 0;
            p.resources.power.bowl2 = 0;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|e| panic!("{e}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.resources.power.bowl1, 1);
    assert_eq!(player.resources.power.bowl2, 0);
}

#[test]
fn round_tile_bonus_applies_vp_immediately_when_matched() {
    use gaia_engine::game_state::{PlacedStructure, Planet, RoundCondition, RoundTile};
    use gaia_engine::rules::actions::GameAction;

    let coord = HexCoord::new(1, 0);
    let anchor = HexCoord::new(0, 0);
    let mut hexes = HashMap::new();
    hexes.insert(
        coord,
        Hex {
            coord,
            planet: Some(Planet {
                planet_type: PlanetType::Terra,
                is_gaia_formed: false,
                owner: None,
            }),
            space_tile_kind: None,
            structures: vec![],
            satellites: vec![],
        },
    );
    hexes.insert(
        anchor,
        Hex {
            coord: anchor,
            planet: None,
            space_tile_kind: None,
            structures: vec![PlacedStructure {
                owner: 0,
                kind: gaia_engine::game_state::StructureType::Mine,
            }],
            satellites: vec![],
        },
    );
    let board = BoardState {
        sectors: vec![Sector {
            id: 1,
            rotation: 0,
            origin: HexCoord::new(0, 0),
        }],
        hexes,
        lost_planet: None,
        spaceship_tiles: HashMap::new(),
    };

    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |p| {
            p.faction = Some(FactionId::Terrans);
            p.resources.ore = 10;
            p.resources.credits = 15;
            p.structures = vec![gaia_engine::game_state::Structure {
                hex: anchor,
                kind: gaia_engine::game_state::StructureType::Mine,
            }];
        })
        .with_board(board)
        .with_phase(GamePhase::ActionPhase { active_player: 0 })
        .build();
    state.round_tiles[0] = RoundTile {
        id: 1,
        condition: RoundCondition::BuildMine,
        vp_per_unit: 3,
    };
    state.round = 1;
    let vp_before = state
        .player(0)
        .unwrap_or_else(|| panic!("player 0 exists"))
        .vp;

    RuleEngine::apply_action(&mut state, 0, GameAction::Build { coord })
        .unwrap_or_else(|e| panic!("build should be valid: {e}"));

    let player = state.player(0).unwrap_or_else(|| panic!("player 0 exists"));
    assert_eq!(player.vp, vp_before + 3);
}

#[test]
fn itars_can_gain_advanced_then_standard_technology_without_ending_gaia_phase() {
    use gaia_engine::game_state::{AdvancedTechTile, FederationToken};
    use gaia_engine::rules::actions::TechTileChoice;
    let mut state = GameStateBuilder::new()
        .with_player_fn(0, |player| {
            player.faction = Some(FactionId::Itars);
            player.structures.push(Structure {
                hex: HexCoord::new(0, 0),
                kind: StructureType::PlanetaryInstitute,
            });
            player.resources.power.gaia_forming = 8;
            player.resources.ore = 0;
            player.resources.qic = 0;
        })
        .with_phase(GamePhase::RoundScoring { round: 1 })
        .build();

    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("{error}"));
    resolve_income_order_if_pending(&mut state);
    state.research_board.tech_tile_slots = vec![None; 9];
    state.players[0].resources.ore = 0;
    state.players[0].resources.qic = 0;


    state.players[0].research_tracks.terraforming = 4;
    state.players[0].tech_tiles = vec![TechTile(3)];
    state.players[0].federation_tokens = vec![FederationToken(4)];
    state.research_board.advanced_tech_tiles[0] = Some(AdvancedTechTile(20));
    let advanced = GameAction::ItarsGaiaTechChoice { choice: TechTileChoice::Advanced {
        track: ResearchTrack::Terraforming, covered_tile: TechTile(3), advance_track: Some(ResearchTrack::Science),
    }};
    let before = serde_json::to_string(&state).unwrap_or_else(|error| panic!("test value should serialize: {error}"));
    let mut invalid = state.clone();
    invalid.players[0].federation_tokens.clear();
    assert!(RuleEngine::apply_action(&mut invalid, 0, advanced.clone()).is_err());
    invalid = state.clone(); invalid.players[0].research_tracks.terraforming = 3;
    assert!(RuleEngine::apply_action(&mut invalid, 0, advanced.clone()).is_err());
    invalid = state.clone(); invalid.players[0].resources.power.gaia_forming = 3;
    assert!(RuleEngine::apply_action(&mut invalid, 0, advanced.clone()).is_err());
    assert_eq!(serde_json::to_string(&state).unwrap_or_else(|error| panic!("test value should serialize: {error}")), before);
    assert!(RuleEngine::get_valid_actions(&state, 0).contains(&advanced));
    assert_eq!(state.players[0].itars_ability_uses, 0);
    RuleEngine::apply_action(&mut state, 0, advanced).unwrap_or_else(|error| panic!("test action should succeed: {error}"));
    assert_eq!(state.players[0].itars_ability_uses, 1);
    assert_eq!(state.players[0].resources.power.gaia_forming, 4);
    assert_eq!(state.players[0].covered_tech_tiles, vec![TechTile(3)]);
    assert_eq!(state.players[0].advanced_tech_tiles, vec![AdvancedTechTile(20)]);
    assert_eq!(state.players[0].gray_federation_tokens, vec![FederationToken(4)]);
    assert_eq!(state.players[0].research_tracks.science, 1);
    assert_eq!(state.players[0].research_tracks.terraforming, 4);
    RuleEngine::apply_action(&mut state, 0, GameAction::ItarsGaiaTechChoice { choice: TechTileChoice::Standard {
        tile: TechTile(2), advance_track: Some(ResearchTrack::Economy), bonus_build_coord: None,
    }}).unwrap_or_else(|error| panic!("test action should succeed: {error}"));
    assert_eq!(state.players[0].resources.power.gaia_forming, 0);
    assert_eq!(state.players[0].itars_ability_uses, 2);
    assert!(matches!(state.phase, GamePhase::GaiaDecisionPending { .. }));
}

#[test]
fn itars_gaia_window_opens_when_only_advanced_technology_is_available() {
    use gaia_engine::game_state::{AdvancedTechTile, FederationToken};
    let mut state = GameStateBuilder::new().with_player_fn(0, |player| {
        player.faction = Some(FactionId::Itars);
        player.structures.push(Structure { hex: HexCoord::new(0, 0), kind: StructureType::PlanetaryInstitute });
        player.resources.power.gaia_forming = 4;
        player.research_tracks.terraforming = 4;
        player.tech_tiles = vec![TechTile(3)];
        player.federation_tokens = vec![FederationToken(4)];
    }).with_phase(GamePhase::RoundScoring { round: 1 }).build();
    state.research_board.tech_tiles.clear();
    state.research_board.tech_tile_slots = vec![None; 9];
    state.research_board.advanced_tech_tiles = [Some(AdvancedTechTile(20)), None, None, None, None, None];
    for board in &mut state.spaceship_boards { board.tech_tiles.clear(); }
    RuleEngine::advance_to_next_round(&mut state).unwrap_or_else(|error| panic!("test action should succeed: {error}"));
    resolve_income_order_if_pending(&mut state);
    assert!(matches!(state.phase, GamePhase::GaiaDecisionPending { .. }));
    assert_eq!(state.players[0].resources.power.gaia_forming, 4);
    assert!(RuleEngine::get_valid_actions(&state, 0).iter().any(|action| matches!(
        action, GameAction::ItarsGaiaTechChoice { choice: gaia_engine::rules::actions::TechTileChoice::Advanced { .. } }
    )));
}
