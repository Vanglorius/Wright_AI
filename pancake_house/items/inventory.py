"""Items and environmental weapons for Big Mama's Pancake House.

Items are found on the ground or grabbed from the environment during combat.
They provide temporary stat boosts or single-use attacks.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto


class ItemType(Enum):
    WEAPON = auto()
    HEALING = auto()
    BUFF = auto()
    ENVIRONMENTAL = auto()


@dataclass
class Item:
    name: str
    item_type: ItemType
    description: str
    damage_bonus: int = 0
    heal_amount: int = 0
    defense_bonus: int = 0
    stamina_restore: int = 0
    uses: int = 1  # -1 = unlimited for the round
    burn_damage: int = 0  # per-turn burn if applicable
    stun_chance: float = 0.0
    tier: int = 1  # higher tier items appear in later rounds


# ---------------------------------------------------------------------------
# Regular pick-up items
# ---------------------------------------------------------------------------
COFFEE_MUG = Item(
    "Coffee Mug", ItemType.WEAPON,
    "A heavy ceramic mug. Hurts when it connects.",
    damage_bonus=6, uses=2, tier=1,
)

BUTTER_KNIFE = Item(
    "Butter Knife", ItemType.WEAPON,
    "Not exactly a katana, but it'll do.",
    damage_bonus=4, uses=3, tier=1,
)

SYRUP_BOTTLE = Item(
    "Syrup Bottle", ItemType.WEAPON,
    "Sticky and heavy. Swing it or pour it.",
    damage_bonus=5, burn_damage=2, uses=2, tier=1,
)

PLATE = Item(
    "Plate", ItemType.WEAPON,
    "Fling it like a frisbee.",
    damage_bonus=8, uses=1, stun_chance=0.20, tier=1,
)

SALT_SHAKER = Item(
    "Salt Shaker", ItemType.WEAPON,
    "Aim for the eyes.",
    damage_bonus=3, stun_chance=0.35, uses=2, tier=1,
)

KETCHUP_BOTTLE = Item(
    "Ketchup Bottle", ItemType.WEAPON,
    "Squeeze it in their face, then swing.",
    damage_bonus=5, stun_chance=0.15, uses=2, tier=1,
)

WET_FLOOR_SIGN = Item(
    "Wet Floor Sign", ItemType.WEAPON,
    "Caution: incoming.",
    damage_bonus=10, stun_chance=0.25, uses=2, tier=2,
)

SERVING_TRAY = Item(
    "Serving Tray", ItemType.WEAPON,
    "Shield AND weapon. Versatile.",
    damage_bonus=7, defense_bonus=3, uses=3, tier=2,
)

ROLLING_PIN = Item(
    "Rolling Pin", ItemType.WEAPON,
    "Big Mama keeps one behind the counter.",
    damage_bonus=12, uses=3, tier=3,
)

CAST_IRON_SKILLET = Item(
    "Cast Iron Skillet", ItemType.WEAPON,
    "Grandma's weapon of choice. Devastating.",
    damage_bonus=18, stun_chance=0.40, uses=2, tier=3,
)

# ---------------------------------------------------------------------------
# Healing / Buff items
# ---------------------------------------------------------------------------
STACK_OF_PANCAKES = Item(
    "Stack of Pancakes", ItemType.HEALING,
    "Eat up. +30 HP.",
    heal_amount=30, uses=1, tier=1,
)

COFFEE_CUP = Item(
    "Cup of Coffee", ItemType.BUFF,
    "Black coffee. Restores stamina and sharpens reflexes.",
    stamina_restore=25, uses=1, tier=1,
)

ENERGY_DRINK = Item(
    "Energy Drink", ItemType.BUFF,
    "Someone left this on the counter. Full stamina restore.",
    stamina_restore=50, uses=1, tier=2,
)

BISCUITS_AND_GRAVY = Item(
    "Biscuits & Gravy", ItemType.HEALING,
    "Comfort food. +50 HP.",
    heal_amount=50, uses=1, tier=2,
)

BIG_MAMA_SPECIAL = Item(
    "Big Mama's Special Plate", ItemType.HEALING,
    "The house special. Full HP restore.",
    heal_amount=999, uses=1, tier=4,
)

# ---------------------------------------------------------------------------
# Environmental items (interactive scenery)
# ---------------------------------------------------------------------------
HOT_GRIDDLE = Item(
    "Hot Griddle", ItemType.ENVIRONMENTAL,
    "Slam their face on the sizzling flat-top!",
    damage_bonus=15, burn_damage=5, uses=1, tier=2,
)

DEEP_FRYER = Item(
    "Deep Fryer", ItemType.ENVIRONMENTAL,
    "Dunk a hand in 375-degree oil. Brutal.",
    damage_bonus=20, burn_damage=8, uses=1, tier=3,
)

JUKEBOX = Item(
    "Jukebox", ItemType.ENVIRONMENTAL,
    "Body-check someone into the jukebox.",
    damage_bonus=14, stun_chance=0.30, uses=1, tier=2,
)

BOOTH_TABLE = Item(
    "Booth Table", ItemType.ENVIRONMENTAL,
    "Flip it over onto your enemy.",
    damage_bonus=12, stun_chance=0.20, uses=1, tier=1,
)

NAPKIN_DISPENSER = Item(
    "Napkin Dispenser", ItemType.ENVIRONMENTAL,
    "Heavy metal box. Satisfying thunk.",
    damage_bonus=8, stun_chance=0.15, uses=1, tier=1,
)

FIRE_EXTINGUISHER = Item(
    "Fire Extinguisher", ItemType.ENVIRONMENTAL,
    "Spray it to blind, swing it to hurt.",
    damage_bonus=16, stun_chance=0.35, uses=1, tier=3,
)

MOPBUCKET = Item(
    "Mop Bucket", ItemType.ENVIRONMENTAL,
    "Dirty water and a heavy bucket. Slip hazard.",
    damage_bonus=6, stun_chance=0.40, uses=1, tier=1,
)


# ---------------------------------------------------------------------------
# Loot tables
# ---------------------------------------------------------------------------
REGULAR_ITEMS: list[Item] = [
    COFFEE_MUG, BUTTER_KNIFE, SYRUP_BOTTLE, PLATE, SALT_SHAKER,
    KETCHUP_BOTTLE, WET_FLOOR_SIGN, SERVING_TRAY, ROLLING_PIN,
    CAST_IRON_SKILLET, STACK_OF_PANCAKES, COFFEE_CUP, ENERGY_DRINK,
    BISCUITS_AND_GRAVY,
]

ENVIRONMENTAL_ITEMS: list[Item] = [
    HOT_GRIDDLE, DEEP_FRYER, JUKEBOX, BOOTH_TABLE,
    NAPKIN_DISPENSER, FIRE_EXTINGUISHER, MOPBUCKET,
]

ALL_ITEMS: list[Item] = REGULAR_ITEMS + ENVIRONMENTAL_ITEMS


def get_random_item(max_tier: int = 1) -> Item:
    """Return a random item whose tier is <= max_tier."""
    eligible = [it for it in REGULAR_ITEMS if it.tier <= max_tier]
    if not eligible:
        eligible = [COFFEE_MUG]
    chosen = random.choice(eligible)
    # Return a copy so uses are independent
    return Item(
        chosen.name, chosen.item_type, chosen.description,
        chosen.damage_bonus, chosen.heal_amount, chosen.defense_bonus,
        chosen.stamina_restore, chosen.uses, chosen.burn_damage,
        chosen.stun_chance, chosen.tier,
    )


def get_random_environmental() -> Item:
    """Return a random environmental item."""
    chosen = random.choice(ENVIRONMENTAL_ITEMS)
    return Item(
        chosen.name, chosen.item_type, chosen.description,
        chosen.damage_bonus, chosen.heal_amount, chosen.defense_bonus,
        chosen.stamina_restore, chosen.uses, chosen.burn_damage,
        chosen.stun_chance, chosen.tier,
    )
