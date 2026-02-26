"""Character roster for Big Mama's Pancake House.

Every character has base stats that the game engine scales per-round.
Characters are grouped into tiers that determine when they appear.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pancake_house.core.moves import (
    Move, ALL_BASIC_MOVES, BIG_MAMA_MOVES,
    HEADBUTT, ELBOW_DROP, DOUBLE_PUNCH, TAKEDOWN,
    HAYMAKER, BODY_SLAM, SPINNING_BACKFIST,
    SUPLEX, GROUND_AND_POUND, CHAIR_SHOT,
    SYRUP_SPLASH, TABLE_FLIP,
)


@dataclass
class CharacterTemplate:
    """Blueprint for an NPC or boss."""
    name: str
    title: str
    base_hp: int
    base_stamina: int
    moves: list[Move]
    tier: int  # 1 = early rounds, 5 = Big Mama
    description: str
    hp_scale: float = 1.0  # multiplied by round number
    stamina_scale: float = 1.0


# ---------------------------------------------------------------------------
# Tier 1 — The Early Birds (Rounds 1-2)
# ---------------------------------------------------------------------------
DRUNK_COLLEGE_KID = CharacterTemplate(
    name="Chad", title="The Drunk College Kid",
    base_hp=60, base_stamina=50,
    moves=ALL_BASIC_MOVES[:3],  # Punch, Slap, Kick only
    tier=1,
    description="Just got cut off at the bar. Looking for trouble.",
)

HANGRY_TRUCKER = CharacterTemplate(
    name="Earl", title="The Hangry Trucker",
    base_hp=80, base_stamina=60,
    moves=[*ALL_BASIC_MOVES, HEADBUTT],
    tier=1,
    description="Been driving 14 hours. His waffles were cold.",
    hp_scale=1.1,
)

KAREN = CharacterTemplate(
    name="Karen", title="The Manager Demander",
    base_hp=55, base_stamina=70,
    moves=[*ALL_BASIC_MOVES, DOUBLE_PUNCH],
    tier=1,
    description="She WILL see the manager. And she WILL swing on you first.",
)

# ---------------------------------------------------------------------------
# Tier 2 — The Regulars (Rounds 3-4)
# ---------------------------------------------------------------------------
LINE_COOK_MIKE = CharacterTemplate(
    name="Mike", title="The Line Cook",
    base_hp=90, base_stamina=80,
    moves=[*ALL_BASIC_MOVES, HEADBUTT, ELBOW_DROP, TAKEDOWN],
    tier=2,
    description="Works the overnight shift. Knows how to use a spatula as a weapon.",
    hp_scale=1.15,
)

OFF_DUTY_BOUNCER = CharacterTemplate(
    name="Tyrone", title="The Off-Duty Bouncer",
    base_hp=110, base_stamina=70,
    moves=[*ALL_BASIC_MOVES, HEADBUTT, BODY_SLAM, HAYMAKER],
    tier=2,
    description="Came in for a quiet meal. Peace was never an option.",
    hp_scale=1.2,
)

THE_COUPLE = CharacterTemplate(
    name="Ray & Tina", title="The Arguing Couple",
    base_hp=85, base_stamina=90,
    moves=[*ALL_BASIC_MOVES, DOUBLE_PUNCH, SPINNING_BACKFIST, SYRUP_SPLASH],
    tier=2,
    description="They fight each other AND you. Tag team from hell.",
    hp_scale=1.1, stamina_scale=1.2,
)

# ---------------------------------------------------------------------------
# Tier 3 — The Veterans (Rounds 5-6)
# ---------------------------------------------------------------------------
DISHWASHER_D = CharacterTemplate(
    name="D-Money", title="The Dishwasher",
    base_hp=100, base_stamina=100,
    moves=[*ALL_BASIC_MOVES, SUPLEX, GROUND_AND_POUND, TABLE_FLIP, TAKEDOWN],
    tier=3,
    description="Been working here 12 years. Seen things. Done things.",
    hp_scale=1.25, stamina_scale=1.15,
)

EX_WRESTLER = CharacterTemplate(
    name="Hector", title="The Ex-Pro Wrestler",
    base_hp=130, base_stamina=85,
    moves=[*ALL_BASIC_MOVES, SUPLEX, BODY_SLAM, ELBOW_DROP, HAYMAKER, CHAIR_SHOT],
    tier=3,
    description="Used to be on TV. Now he's at Pancake House at 3 AM.",
    hp_scale=1.3, stamina_scale=1.1,
)

SHIFT_MANAGER = CharacterTemplate(
    name="Denise", title="The Shift Manager",
    base_hp=120, base_stamina=110,
    moves=[*ALL_BASIC_MOVES, HEADBUTT, HAYMAKER, GROUND_AND_POUND, SPINNING_BACKFIST, TABLE_FLIP],
    tier=3,
    description="She runs this place at night. Step up and find out.",
    hp_scale=1.25, stamina_scale=1.2,
)

# ---------------------------------------------------------------------------
# Tier 4 — Mini-Boss
# ---------------------------------------------------------------------------
UNCLE_LEROY = CharacterTemplate(
    name="Uncle Leroy", title="Big Mama's Brother",
    base_hp=160, base_stamina=120,
    moves=[
        *ALL_BASIC_MOVES, HEADBUTT, HAYMAKER, BODY_SLAM,
        SUPLEX, GROUND_AND_POUND, CHAIR_SHOT, TABLE_FLIP,
    ],
    tier=4,
    description="Nobody touches Big Mama while Leroy's still standing.",
    hp_scale=1.35, stamina_scale=1.3,
)

# ---------------------------------------------------------------------------
# Tier 5 — THE FINAL BOSS
# ---------------------------------------------------------------------------
BIG_MAMA = CharacterTemplate(
    name="Big Mama", title="Owner & Operator",
    base_hp=250, base_stamina=200,
    moves=BIG_MAMA_MOVES,
    tier=5,
    description=(
        "She built this place with her bare hands. "
        "She WILL tear you apart with those same hands."
    ),
    hp_scale=1.5, stamina_scale=1.4,
)


# ---------------------------------------------------------------------------
# Roster access helpers
# ---------------------------------------------------------------------------
ALL_NPCS: list[CharacterTemplate] = [
    DRUNK_COLLEGE_KID, HANGRY_TRUCKER, KAREN,
    LINE_COOK_MIKE, OFF_DUTY_BOUNCER, THE_COUPLE,
    DISHWASHER_D, EX_WRESTLER, SHIFT_MANAGER,
    UNCLE_LEROY,
]

BOSS: CharacterTemplate = BIG_MAMA


def get_npcs_for_tier(tier: int) -> list[CharacterTemplate]:
    """Return all NPC templates whose tier is <= the given tier."""
    return [npc for npc in ALL_NPCS if npc.tier <= tier]


def get_tier_for_round(round_num: int) -> int:
    """Map a round number to an NPC tier."""
    if round_num <= 2:
        return 1
    if round_num <= 4:
        return 2
    if round_num <= 6:
        return 3
    return 4
