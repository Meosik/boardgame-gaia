import { useState } from 'react';
import { GaiaPowerTransfer, ResourceTokens, type DisplayResource } from './ResourceTokens';
import { TerraformingToken } from './TerraformingToken';
import { FACTION_STRUCTURE_COLOR, structureImageSrc } from '../assets/structureImages';
import {
  FREE_ACTIONS,
  availableNevlasBundles,
  isFreeActionAvailableToPlayer,
  maxFreeActionCount,
} from './freeActions';
import type {
  BoardState,
  FactionId,
  FreeActionKind,
  GameAction,
  Hex,
  HexCoord,
  PlanetType,
  PlayerState,
} from '../types/game';

const STANDARD_PLANET_RING: PlanetType[] = [
  'Terra', 'Oxide', 'Volcanic', 'Desert', 'Swamp', 'Titanium', 'Ice',
];

const RESOURCE_LABEL: Record<DisplayResource, string> = {
  ore: '광석',
  credits: '크레딧',
  knowledge: '지식',
  qic: '정보 큐브',
  power: '파워',
};

const HOME_PLANET_BY_FACTION: Record<FactionId, PlanetType> = {
  Terrans: 'Terra',
  Lantids: 'Terra',
  Xenos: 'Desert',
  Gleens: 'Desert',
  Taklons: 'Swamp',
  Ambas: 'Swamp',
  HadschHallas: 'Oxide',
  Ivits: 'Oxide',
  Geodens: 'Volcanic',
  BalTaks: 'Volcanic',
  Firaks: 'Titanium',
  Bescods: 'Titanium',
  Nevlas: 'Ice',
  Itars: 'Ice',
  Tinkeroids: 'Asteroid',
  Darkanians: 'Asteroid',
  Moweyds: 'ProtoPlanet',
  SpaceGiants: 'ProtoPlanet',
};

export interface BuildActionPreview {
  action: GameAction;
  rangeBonus?: number;
  freeTerraformingSteps?: number;
  extraCredits?: number;
  extraKnowledge?: number;
  extraQic?: number;
  unlimitedRange?: boolean;
  waiveMineCost?: boolean;
}

/** One way to cover the terraforming steps of the planet in the popup: plain ore, a terraforming
 * power action, or the terraforming round booster. The owner of the popup state switches it. */
export interface TerraformPaymentOption {
  key: string;
  label: string;
  active?: boolean;
  disabled?: boolean;
  onSelect: () => void;
}

type ShortResource = 'ore' | 'credits' | 'qic';

/** Free conversions (rulebook p.15 and faction abilities) that produce the resource a build is
 * short of, in the order the buttons appear. `BurnPower` only feeds the power conversions. */
const SHORTFALL_CONVERSIONS: Record<ShortResource, FreeActionKind[]> = {
  ore: ['PowerToOre', 'QicToOre', 'CreditsToOre', 'BurnPower'],
  credits: ['PowerToCredit', 'KnowledgeToCredit', 'BurnPower'],
  qic: ['PowerToQic', 'CreditsToQic', 'GaiaformerToQic', 'BurnPower'],
};

interface Props {
  anchor: { x: number; y: number };
  hex: Hex;
  player: PlayerState;
  players: PlayerState[];
  board: BoardState;
  buildAction?: BuildActionPreview;
  powerAction?: { id: 2 | 6; freeTerraformingSteps: number };
  /** Other ways to pay the terraforming steps; shown only when the planet needs terraforming. */
  terraformOptions?: TerraformPaymentOption[];
  /** Sends one free conversion. When set, the popup offers the conversions that cover a
   * shortfall of ore, credits or information cubes for this build. */
  onFreeAction?: (kind: FreeActionKind, count?: number) => void;
  suppressTerraformOreConfirmation?: boolean;
  onSuppressTerraformOreConfirmation?: () => void;
  onConfirm: (action: GameAction) => void;
  onClose: () => void;
}

function ringDistance(from: PlanetType, to: PlanetType): number | null {
  const fromIndex = STANDARD_PLANET_RING.indexOf(from);
  const toIndex = STANDARD_PLANET_RING.indexOf(to);
  if (fromIndex < 0 || toIndex < 0) return null;
  const direct = Math.abs(fromIndex - toIndex);
  return Math.min(direct, STANDARD_PLANET_RING.length - direct);
}

export function terraformingStepsFor(
  target: PlanetType,
  player: PlayerState,
  players: PlayerState[],
): number | null {
  if (target === 'ProtoPlanet') return 3;
  if (!STANDARD_PLANET_RING.includes(target) || !player.faction) return null;
  if (player.faction === 'Darkanians') return 1;
  if (player.faction === 'SpaceGiants') return 2;
  if (player.faction === 'Tinkeroids' || player.faction === 'Moweyds') {
    if (player.expensive_terraforming_planet_types?.length) {
      return player.expensive_terraforming_planet_types.includes(target) ? 3 : 1;
    }
    const expensive = players
      .filter(({ player_id }) => player_id !== player.player_id)
      .some(({ faction }) => faction !== null && HOME_PLANET_BY_FACTION[faction] === target);
    return expensive ? 3 : 1;
  }
  return ringDistance(HOME_PLANET_BY_FACTION[player.faction], target);
}

function buildResources(target: PlanetType, faction: FactionId | null): Partial<Record<DisplayResource, number>> {
  if (target === 'Asteroid') return {};
  if (target !== 'Gaia') return { ore: 1, credits: 2 };
  if (faction === 'Gleens') return { ore: 2, credits: 2 };
  return {
    ore: 1,
    credits: 2,
    qic: faction === 'Darkanians' || faction === 'SpaceGiants' ? 2 : 1,
  };
}

const NAVIGATION_RANGE = [1, 1, 2, 2, 3, 4] as const;
const HEX_DIRECTIONS = [
  [1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1],
] as const;

function coordKey(coord: HexCoord): string {
  return `${coord.q},${coord.r}`;
}

export function informationCubesNeededForRange(
  board: BoardState,
  player: PlayerState,
  target: HexCoord,
  rangeBonus = 0,
): number | null {
  const starts = player.structures.map(({ hex: coord }) => coord);
  if (board.lost_planet) {
    const lostPlanet = board.hexes[coordKey(board.lost_planet)]?.planet;
    if (lostPlanet?.owner === player.player_id) starts.push(board.lost_planet);
  }
  if (starts.length === 0) return null;

  const queue = starts.map((coord) => ({ coord, distance: 0 }));
  const visited = new Set(queue.map(({ coord }) => coordKey(coord)));
  let distance: number | null = starts.some((coord) => coordKey(coord) === coordKey(target)) ? 0 : null;
  for (let index = 0; index < queue.length && distance === null; index += 1) {
    const current = queue[index];
    for (const [dq, dr] of HEX_DIRECTIONS) {
      const neighbor = { q: current.coord.q + dq, r: current.coord.r + dr };
      const key = coordKey(neighbor);
      if (!(key in board.hexes) || visited.has(key)) continue;
      const nextDistance = current.distance + 1;
      if (key === coordKey(target)) {
        distance = nextDistance;
        break;
      }
      visited.add(key);
      queue.push({ coord: neighbor, distance: nextDistance });
    }
  }
  if (distance === null) return null;

  const basicRange = NAVIGATION_RANGE[
    Math.min(player.research_tracks.navigation, NAVIGATION_RANGE.length - 1)
  ] + Number(Boolean(
    player.tech_tiles?.includes(12) && !player.covered_tech_tiles?.includes(12),
  ));
  return Math.max(0, Math.ceil((distance - basicRange - rangeBonus) / 2));
}

export function rangeRequirementNotice(
  informationCubesNeeded: number | null,
  selectedInformationCubes: number,
): string | null {
  if (informationCubesNeeded === null) {
    return '현재 건물에서 이 행성까지의 사거리를 계산할 수 없습니다.';
  }
  if (informationCubesNeeded === 0) return null;
  if (selectedInformationCubes === 0) {
    return `사거리가 부족합니다. 정보 큐브 ${informationCubesNeeded}개가 필요합니다. 먼저 우측에서 사거리를 추가하세요.`;
  }
  if (selectedInformationCubes < informationCubesNeeded) {
    return `선택한 +${selectedInformationCubes * 2} 사거리로도 부족합니다. 정보 큐브를 ${informationCubesNeeded - selectedInformationCubes}개 더 추가하세요.`;
  }
  return null;
}

function availableGaiaformers(player: PlayerState): number {
  return Math.max(
    0,
    player.gaiaformers_total
      - player.gaiaformers_deployed
      - player.resources.spent_gaia_formers
      - (player.gaiaformers_in_gaia_area ?? 0),
  );
}

function terraformingOreCost(steps: number | null, level: number): number {
  if (steps === null) return 0;
  const orePerStep = level <= 1 ? 3 : level === 2 ? 2 : 1;
  return steps * orePerStep;
}

export function PlanetActionPopup({
  anchor,
  hex,
  player,
  players,
  board,
  powerAction,
  buildAction,
  terraformOptions,
  onFreeAction,
  suppressTerraformOreConfirmation = false,
  onSuppressTerraformOreConfirmation,
  onConfirm,
  onClose,
}: Props) {
  const [confirming, setConfirming] = useState(false);
  const [confirmingTerraformOre, setConfirmingTerraformOre] = useState(false);
  const [skipTerraformOreConfirmation, setSkipTerraformOreConfirmation] = useState(false);
  const planet = hex.planet;
  if (!planet) return null;

  const target = planet.is_gaia_formed ? 'Gaia' : planet.planet_type;
  const actionType = target === 'Transdim' ? 'GaiaFormation' : 'Build';
  const actionLabel = actionType === 'GaiaFormation' ? '가이아 프로젝트 시작' : '광산 건설';
  const actionIcon = actionType === 'GaiaFormation' || target === 'Asteroid' ? 'gaiaformer' : 'mine';
  const width = 252;
  const left = Math.max(12, Math.min(anchor.x + 14, window.innerWidth - width - 12));
  const resources = actionType === 'GaiaFormation' ? {} : buildResources(target, player.faction);
  if (buildAction?.waiveMineCost && actionType === 'Build' && target !== 'Asteroid') {
    resources.ore = Math.max(0, (resources.ore ?? 0) - 1);
    resources.credits = 0;
  }
  if (planet.is_gaia_formed && planet.planet_type === 'Transdim' && planet.owner === player.player_id) delete resources.qic;
  if (buildAction?.extraCredits) resources.credits = (resources.credits ?? 0) + buildAction.extraCredits;
  if (buildAction?.extraKnowledge) resources.knowledge = (resources.knowledge ?? 0) + buildAction.extraKnowledge;
  if (buildAction?.extraQic) resources.qic = (resources.qic ?? 0) + buildAction.extraQic;
  const steps = terraformingStepsFor(target, player, players);
  const terraformingStepsUsed = actionType === 'Build' && steps !== null ? steps : 0;
  const remainingTerraformingSteps = Math.max(
    0,
    terraformingStepsUsed - (buildAction?.freeTerraformingSteps ?? powerAction?.freeTerraformingSteps ?? 0),
  );
  const consumesPowerAction = powerAction !== undefined && terraformingStepsUsed > 0;
  const rangeQic = buildAction?.unlimitedRange ? 0 : informationCubesNeededForRange(board, player, hex.coord, buildAction?.rangeBonus ?? 0);
  const displayedResources = { ...resources };
  if ((rangeQic ?? 0) > 0) displayedResources.qic = (displayedResources.qic ?? 0) + (rangeQic ?? 0);
  const terraformingOreNeeded = target === 'Gaia' || target === 'Asteroid'
    ? 0
    : terraformingOreCost(remainingTerraformingSteps, player.research_tracks.terraforming);
  const buildOreNeeded = (resources.ore ?? 0) + terraformingOreNeeded;
  const hasMinePiece = player.structures.filter(({ kind }) => kind === 'Mine').length < 8;
  const hasDisplayedResources = player.resources.ore >= buildOreNeeded
    && player.resources.knowledge >= (resources.knowledge ?? 0)
    && player.resources.credits >= (resources.credits ?? 0)
    && player.resources.qic >= (displayedResources.qic ?? 0);
  const gaiaPowerCost = [Number.POSITIVE_INFINITY, 6, 6, 4, 3, 3][
    Math.min(player.research_tracks.gaia, 5)
  ];
  const activePower = player.resources.power.bowl1
    + player.resources.power.bowl2
    + player.resources.power.bowl3
    + Number(['Area1', 'Area2', 'Area3'].includes(player.resources.power.brainstone ?? ''));
  const canConfirmGaiaFormation = player.research_tracks.gaia > 0
    && availableGaiaformers(player) > 0
    && rangeQic !== null
    && player.resources.qic >= rangeQic
    && activePower >= gaiaPowerCost;
  const canConfirmBuild = (!buildAction || (target !== 'Transdim' && hex.structures.length === 0 && (planet.owner === null || (planet.owner === player.player_id && planet.is_gaia_formed))))
    && hasMinePiece
    && rangeQic !== null
    && hasDisplayedResources
    && (target !== 'Asteroid' || availableGaiaformers(player) > 0);
  const canConfirm = actionType === 'GaiaFormation' ? canConfirmGaiaFormation : canConfirmBuild;
  const confirmedAction = buildAction?.action ?? (consumesPowerAction
    ? { type: 'PowerAction' as const, id: powerAction.id, coord: hex.coord }
    : { type: actionType, coord: hex.coord } as Extract<GameAction, { type: 'Build' | 'GaiaFormation' }>);

  function submitAction() {
    if (terraformingOreNeeded > 0 && !suppressTerraformOreConfirmation) {
      setConfirmingTerraformOre(true);
      return;
    }
    onConfirm(confirmedAction);
  }

  function confirmTerraformOreSpend() {
    if (skipTerraformOreConfirmation) onSuppressTerraformOreConfirmation?.();
    onConfirm(confirmedAction);
  }

  const paymentOptions = actionType === 'Build' && terraformingStepsUsed > 0 ? terraformOptions ?? [] : [];
  const qicNeeded = displayedResources.qic ?? 0;
  const shortfall: Record<ShortResource, number> = {
    ore: Math.max(0, buildOreNeeded - player.resources.ore),
    credits: Math.max(0, (resources.credits ?? 0) - player.resources.credits),
    qic: Math.max(0, qicNeeded - player.resources.qic),
  };
  const shortResources = (['ore', 'credits', 'qic'] as const).filter((resource) => shortfall[resource] > 0);
  const conversionKinds = onFreeAction
    ? [...new Set(shortResources.flatMap((resource) => SHORTFALL_CONVERSIONS[resource]))]
    : [];
  const quickConversions = FREE_ACTIONS.filter((option) => (
    conversionKinds.includes(option.kind)
    && isFreeActionAvailableToPlayer(player, option)
    && maxFreeActionCount(player, option) >= 1
    // An information cube this build itself needs is not offered as ore.
    && (option.kind !== 'QicToOre' || player.resources.qic > qicNeeded)
  ));
  // Nevlas' institute: 2 credits cost the same 1 token as 1 credit, so that bundle helps at any
  // credit shortfall. 2 ore cost 3 tokens against 2 for 1 ore, so that one needs a shortfall of 2.
  const quickBundles = availableNevlasBundles(player).filter((bundle) => (
    conversionKinds.includes(bundle.kind)
    && player.resources.power.bowl3 >= bundle.tokens
    && (bundle.kind === 'PowerToCredit' ? shortfall.credits > 0 : shortfall.ore >= 2)
  ));
  const quickRows = quickConversions.length + quickBundles.length;
  const specialCostRows = paymentOptions.length + quickRows
    + Number(paymentOptions.length > 0) + Number(quickRows > 0);
  const top = Math.max(56, Math.min(anchor.y - 32, window.innerHeight - 280 - specialCostRows * 32));

  const structureColor = player.faction ? FACTION_STRUCTURE_COLOR[player.faction] : 'gray';
  const specialCosts = specialCostRows > 0 && (
    <div className="planet-action-special-costs" role="group" aria-label="특수 비용">
      {paymentOptions.length > 0 && (
        <>
          <small>테라포밍 {terraformingStepsUsed}단계 지불 방법</small>
          {paymentOptions.map((option) => (
            <button
              key={option.key}
              type="button"
              className={`planet-action-special-cost${option.active ? ' planet-action-special-cost--active' : ''}`}
              aria-pressed={option.active ?? false}
              disabled={option.disabled}
              onClick={option.onSelect}
            >
              {option.label}
            </button>
          ))}
        </>
      )}
      {quickRows > 0 && (
        <>
          <small>
            부족한 자원 바꾸기 ({shortResources
              .map((resource) => `${RESOURCE_LABEL[resource]} ${shortfall[resource]}`)
              .join(', ')})
          </small>
          {quickConversions.map((option) => (
            <button
              key={option.kind}
              type="button"
              className="planet-action-special-cost"
              onClick={() => onFreeAction?.(option.kind)}
            >
              {option.label}
            </button>
          ))}
          {quickBundles.map((bundle) => (
            <button
              key={`${bundle.kind}:${bundle.count}`}
              type="button"
              className="planet-action-special-cost"
              onClick={() => onFreeAction?.(bundle.kind, bundle.count)}
            >
              {bundle.label}
            </button>
          ))}
        </>
      )}
    </div>
  );
  const costSummary = (
    <div className="planet-action-cost-summary">
      {(rangeQic ?? 0) > 0 && (
        <small className="planet-action-range-note">
          사거리 +{(rangeQic ?? 0) * 2}: 정보 큐브 {rangeQic}개 사용
        </small>
      )}
      {Object.keys(displayedResources).length > 0 && (
        <ResourceTokens
          compact
          label={`필요 자원: ${Object.entries(displayedResources)
            .map(([resource, amount]) => `${RESOURCE_LABEL[resource as DisplayResource]} ${amount}`)
            .join(', ')}`}
          values={displayedResources}
        />
      )}
      {remainingTerraformingSteps > 0 && <TerraformingToken steps={remainingTerraformingSteps} />}
      {actionType === 'GaiaFormation' && Number.isFinite(gaiaPowerCost) && (
        <GaiaPowerTransfer value={gaiaPowerCost} />
      )}
      {consumesPowerAction && (
        <span className="planet-action-power-terraforming">
          무료 테라포밍 {Math.min(terraformingStepsUsed, powerAction.freeTerraformingSteps)}
        </span>
      )}
      {(actionType === 'GaiaFormation' || target === 'Asteroid') && (
        <span className="planet-action-gaiaformer-cost">
          <img src={structureImageSrc(structureColor, 'gaiaformer')} alt="" />
          <strong>1</strong>
        </span>
      )}
    </div>
  );

  return (
    <>
      <button
        type="button"
        className="board-context-popup-scrim"
        aria-label="행동 취소"
        onClick={onClose}
      />
      <aside
        className="structure-action-popup planet-action-popup"
        style={{ left, top, width }}
        role="dialog"
        aria-label={`${actionLabel} 행동 팝업`}
      >
        {confirmingTerraformOre ? (
          <div className="terraform-ore-confirmation">
            <strong>테라포밍 광석 사용 확인</strong>
            <p>
              테라포밍 {remainingTerraformingSteps}단계에 광석 {terraformingOreNeeded}개를 추가로 사용합니다.
            </p>
            <label>
              <input
                type="checkbox"
                checked={skipTerraformOreConfirmation}
                onChange={(event) => setSkipTerraformOreConfirmation(event.target.checked)}
              />
              이 게임 동안 다시 보지 않기
            </label>
            <div className="terraform-ore-confirmation__actions">
              <button type="button" onClick={() => setConfirmingTerraformOre(false)}>돌아가기</button>
              <button type="button" className="interaction-confirm" onClick={confirmTerraformOreSpend}>
                광석 {terraformingOreNeeded}개 사용 확인
              </button>
            </div>
          </div>
        ) : !confirming ? (
          <button
            type="button"
            className="planet-rulebook-action"
            aria-label={actionLabel}
            onClick={() => setConfirming(true)}
          >
            <span className="planet-rulebook-action__primary">
              <img src={structureImageSrc(structureColor, actionIcon)} alt="" aria-hidden="true" />
              <strong>{actionLabel}</strong>
            </span>
            {costSummary}
          </button>
        ) : (
          <>
            <div className="interaction-selection-title interaction-selection-title--source">
              <span className="interaction-source-icon">✓</span>
              <div><small>실행할 행동</small><h3>{actionLabel}</h3></div>
            </div>
            <div className="interaction-costs interaction-costs--tokens">
              {target === 'Asteroid' ? (
                <span className="planet-special-cost">
                  <img src={structureImageSrc(structureColor, 'gaiaformer')} alt="" />
                  <strong>1개 영구 소모</strong>
                  <ResourceTokens label="광산 건설비" values={displayedResources} />
                </span>
              ) : actionType === 'GaiaFormation' ? (
                <span className="planet-special-cost">
                  <img src={structureImageSrc(structureColor, 'gaiaformer')} alt="" />
                  <strong>가이아포머 1개</strong>
                  <small>
                    <GaiaPowerTransfer value={gaiaPowerCost} />
                    현재 이동 가능 {activePower}개
                  </small>
                </span>
              ) : (
                <>
                  <ResourceTokens
                    label={`광산 건설비: ${Object.entries(displayedResources)
                      .map(([resource, amount]) => `${RESOURCE_LABEL[resource as DisplayResource]} ${amount}`)
                      .join(', ')}`}
                    values={displayedResources}
                  />
                  {remainingTerraformingSteps > 0 && (
                    <TerraformingToken steps={remainingTerraformingSteps} />
                  )}
                  {consumesPowerAction && (
                    <span className="planet-action-power-terraforming">
                      파워 행동 무료 테라포밍 {Math.min(
                        terraformingStepsUsed,
                        powerAction.freeTerraformingSteps,
                      )}단계 적용
                    </span>
                  )}
                </>
              )}
            </div>
            <button
              type="button"
              className="interaction-confirm"
              disabled={!canConfirm}
              title={!canConfirm ? '필요 자원, 가이아포머 또는 사거리가 부족합니다.' : undefined}
              onClick={submitAction}
            >
              {canConfirm ? '행동 확정' : '필요 자원 부족'}
            </button>
          </>
        )}
        {!confirmingTerraformOre && specialCosts}
      </aside>
    </>
  );
}
