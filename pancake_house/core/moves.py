"""Move definitions and the move unlock system for Big Mama's Pancake House."""

from dataclasses import dataclass, field


@dataclass
class Move:
    name: str
    damage: int
    accuracy: float  # 0.0 - 1.0
    stamina_cost: int
    description: str
    is_special: bool = False
    stun_chance: float = 0.0  # chance to skip opponent's next turn
    bleed_damage: int = 0  # damage per turn for 3 turns
    heal_amount: int = 0
    hits_all: bool = False  # for free-for-all, hits all enemies
    unlock_round: int = 1  # round at which this move becomes available


# ---------------------------------------------------------------------------
# Universal moves (available to everyone from Round 1)
# ---------------------------------------------------------------------------
PUNCH = Move("Punch", 8, 0.90, 5, "A solid right hook.")
SLAP = Move("Slap", 5, 0.95, 3, "An open-handed smack. Disrespectful.")
KICK = Move("Kick", 10, 0.80, 8, "A heavy boot to the midsection.")
BLOCK = Move("Block", 0, 1.0, 4, "Brace yourself. Reduces incoming damage.", heal_amount=0)
TRASH_TALK = Move("Trash Talk", 0, 1.0, 0, "Talk smack to recover stamina.", heal_amount=0)

# ---------------------------------------------------------------------------
# Unlockable moves (scale with round progression)
# ---------------------------------------------------------------------------
HEADBUTT = Move("Headbutt", 14, 0.70, 12, "Skull meets skull.", stun_chance=0.25, unlock_round=2)
ELBOW_DROP = Move("Elbow Drop", 16, 0.65, 14, "Flying elbow from the counter!", unlock_round=2)
HAYMAKER = Move("Haymaker", 20, 0.55, 18, "Wind up and let it fly.", stun_chance=0.35, unlock_round=3)
BODY_SLAM = Move(
    "Body Slam", 22, 0.50, 20,
    "Pick 'em up and put 'em down.", stun_chance=0.40, unlock_round=3,
)
SUPLEX = Move(
    "Suplex", 28, 0.45, 25,
    "Grab 'em by the waist and send 'em over.", stun_chance=0.50, unlock_round=4,
)
SPINNING_BACKFIST = Move(
    "Spinning Backfist", 18, 0.60, 15,
    "A flashy 360 strike.", unlock_round=3,
)
DOUBLE_PUNCH = Move(
    "Double Punch", 14, 0.75, 12,
    "Left-right combo. Quick and nasty.", unlock_round=2,
)
TAKEDOWN = Move(
    "Takedown", 12, 0.80, 10,
    "Shoot for the legs.", stun_chance=0.30, unlock_round=2,
)
GROUND_AND_POUND = Move(
    "Ground & Pound", 25, 0.60, 22,
    "Get on top and rain down fists.", unlock_round=4,
)
CHAIR_SHOT = Move(
    "Chair Shot", 30, 0.50, 28,
    "Grab a chair and swing for the fences.", stun_chance=0.45, is_special=True, unlock_round=5,
)

# ---------------------------------------------------------------------------
# Free-for-all AoE moves
# ---------------------------------------------------------------------------
TABLE_FLIP = Move(
    "Table Flip", 12, 0.70, 20,
    "Flip an entire table into the crowd!", hits_all=True, unlock_round=4,
)
SYRUP_SPLASH = Move(
    "Syrup Splash", 8, 0.85, 15,
    "Hurl a jug of hot syrup. Burns everyone.", hits_all=True,
    bleed_damage=3, unlock_round=3,
)

# ---------------------------------------------------------------------------
# Big Mama exclusive moves
# ---------------------------------------------------------------------------
MAMA_SLAP = Move(
    "Mama's Slap", 35, 0.85, 10,
    "Big Mama's legendary slap. You WILL sit down.", stun_chance=0.60, is_special=True,
)
GRIDDLE_PRESS = Move(
    "Griddle Press", 40, 0.70, 20,
    "Big Mama presses your face on the hot griddle.", bleed_damage=8, is_special=True,
)
APRON_CHOKE = Move(
    "Apron Choke", 15, 0.90, 15,
    "Wraps her apron around your neck.", stun_chance=0.50, is_special=True,
)
CAST_IRON_SLAM = Move(
    "Cast Iron Slam", 50, 0.50, 30,
    "Big Mama brings the cast iron skillet down on your head.", stun_chance=0.70, is_special=True,
)
FINAL_SERVING = Move(
    "The Final Serving", 60, 0.40, 40,
    "Big Mama's ultimate: a full combo ending with a plate to the skull.",
    stun_chance=0.80, is_special=True,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
ALL_BASIC_MOVES = [PUNCH, SLAP, KICK, BLOCK, TRASH_TALK]

ALL_UNLOCKABLE_MOVES = [
    HEADBUTT, ELBOW_DROP, DOUBLE_PUNCH, TAKEDOWN,
    HAYMAKER, BODY_SLAM, SPINNING_BACKFIST, SYRUP_SPLASH,
    SUPLEX, GROUND_AND_POUND, TABLE_FLIP, CHAIR_SHOT,
]

BIG_MAMA_MOVES = [
    PUNCH, KICK, HEADBUTT, HAYMAKER, BODY_SLAM,
    MAMA_SLAP, GRIDDLE_PRESS, APRON_CHOKE, CAST_IRON_SLAM, FINAL_SERVING,
]


def get_available_moves(current_round: int) -> list[Move]:
    """Return the list of moves a player has unlocked by the given round."""
    moves = list(ALL_BASIC_MOVES)
    for move in ALL_UNLOCKABLE_MOVES:
        if move.unlock_round <= current_round:
            moves.append(move)
    return moves
