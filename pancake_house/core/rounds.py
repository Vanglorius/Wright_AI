"""Round progression system for Big Mama's Pancake House.

Manages the flow of the game: 1v1 rounds, 1-v-many rounds, the free-for-all,
and the final boss fight against Big Mama.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum, auto

from pancake_house.core.combat import Fighter, CombatEngine, StatusEffect
from pancake_house.core.moves import get_available_moves, BLOCK, TRASH_TALK
from pancake_house.characters.roster import (
    CharacterTemplate, ALL_NPCS, BOSS,
    get_npcs_for_tier, get_tier_for_round,
)
from pancake_house.items.inventory import (
    Item, ItemType, get_random_item, get_random_environmental,
)


class RoundType(Enum):
    FIGHT_1V1 = auto()
    FIGHT_1V_MANY = auto()
    FREE_FOR_ALL = auto()
    BOSS_FIGHT = auto()


@dataclass
class Round:
    number: int
    round_type: RoundType
    enemies: list[Fighter]
    environmental_items: list[Item] = field(default_factory=list)
    description: str = ""


def build_fighter_from_template(
    template: CharacterTemplate,
    round_num: int,
) -> Fighter:
    """Create a Fighter instance from a CharacterTemplate scaled to the round."""
    scale = 1 + (round_num - 1) * 0.12
    hp = int(template.base_hp * template.hp_scale * scale)
    stamina = int(template.base_stamina * template.stamina_scale * scale)
    return Fighter(
        name=template.name,
        title=template.title,
        hp=hp,
        max_hp=hp,
        stamina=stamina,
        max_stamina=stamina,
        moves=list(template.moves),
    )


def create_player(name: str) -> Fighter:
    """Create the player's fighter."""
    return Fighter(
        name=name,
        title="The Customer",
        hp=100,
        max_hp=100,
        stamina=80,
        max_stamina=80,
        moves=list(get_available_moves(1)),
        is_player=True,
    )


ROUND_DESCRIPTIONS = {
    1: "The late-night crowd is getting rowdy. Someone bumps into you at the counter...",
    2: "A shouting match breaks out by the register. You're in the middle of it.",
    3: "Chairs are sliding. Plates are flying. The staff is getting involved.",
    4: "The kitchen crew has come out front. This is their turf.",
    5: "The whole restaurant is a war zone. Veterans of the night shift step up.",
    6: "You can feel it — Big Mama is watching. But first, her top people test you.",
    7: "FREE FOR ALL! Everyone in the restaurant is throwing down!",
    8: "The crowd parts. Big Mama steps out from behind the counter. It's time.",
}

TOTAL_ROUNDS = 8
FREE_FOR_ALL_ROUND = 7
BOSS_ROUND = 8


def generate_round(round_num: int, used_npcs: set[str]) -> Round:
    """Generate the opponents and setup for a given round."""

    # -- Boss fight ---
    if round_num == BOSS_ROUND:
        boss = build_fighter_from_template(BOSS, round_num)
        env_items = [get_random_environmental() for _ in range(3)]
        return Round(
            number=round_num,
            round_type=RoundType.BOSS_FIGHT,
            enemies=[boss],
            environmental_items=env_items,
            description=ROUND_DESCRIPTIONS.get(round_num, ""),
        )

    # -- Free-for-all ---
    if round_num == FREE_FOR_ALL_ROUND:
        tier = get_tier_for_round(round_num)
        pool = [t for t in get_npcs_for_tier(tier) if t.name not in used_npcs]
        if len(pool) < 3:
            pool = get_npcs_for_tier(tier)
        chosen = random.sample(pool, min(4, len(pool)))
        enemies = [build_fighter_from_template(t, round_num) for t in chosen]
        env_items = [get_random_environmental() for _ in range(4)]
        return Round(
            number=round_num,
            round_type=RoundType.FREE_FOR_ALL,
            enemies=enemies,
            environmental_items=env_items,
            description=ROUND_DESCRIPTIONS.get(round_num, ""),
        )

    # -- 1v1 or 1-v-many ---
    tier = get_tier_for_round(round_num)
    pool = [t for t in get_npcs_for_tier(tier) if t.name not in used_npcs]
    if not pool:
        pool = get_npcs_for_tier(tier)

    # Rounds 4 and 6 are 1-v-many (fight 2 opponents)
    if round_num in (4, 6):
        count = min(2, len(pool))
        chosen = random.sample(pool, count)
        enemies = [build_fighter_from_template(t, round_num) for t in chosen]
        for t in chosen:
            used_npcs.add(t.name)
        env_items = [get_random_environmental() for _ in range(2)]
        return Round(
            number=round_num,
            round_type=RoundType.FIGHT_1V_MANY,
            enemies=enemies,
            environmental_items=env_items,
            description=ROUND_DESCRIPTIONS.get(round_num, ""),
        )

    # Standard 1v1
    template = random.choice(pool)
    used_npcs.add(template.name)
    enemy = build_fighter_from_template(template, round_num)
    env_items = [get_random_environmental()]
    return Round(
        number=round_num,
        round_type=RoundType.FIGHT_1V1,
        enemies=[enemy],
        environmental_items=env_items,
        description=ROUND_DESCRIPTIONS.get(round_num, ""),
    )


def scale_player_for_round(player: Fighter, round_num: int) -> None:
    """Upgrade the player's stats and move pool between rounds."""
    # Unlock new moves
    player.moves = get_available_moves(round_num)
    # Heal between rounds (partial)
    heal = int(player.max_hp * 0.4)
    player.hp = min(player.max_hp, player.hp + heal)
    # Restore stamina fully
    player.stamina = player.max_stamina
    # Clear status effects
    player.status_effects.clear()
    # Bump max stats slightly each round
    if round_num > 1:
        player.max_hp += 10
        player.hp = min(player.max_hp, player.hp + 10)
        player.max_stamina += 5
        player.stamina = player.max_stamina
