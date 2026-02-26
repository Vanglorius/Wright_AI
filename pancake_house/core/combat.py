"""Combat engine for Big Mama's Pancake House."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from pancake_house.core.moves import Move, BLOCK, TRASH_TALK


@dataclass
class StatusEffect:
    name: str
    damage_per_turn: int
    turns_remaining: int


@dataclass
class CombatResult:
    """Describes what happened on a single action."""
    attacker_name: str
    defender_name: str
    move: Move
    hit: bool
    damage_dealt: int
    was_blocked: bool
    stunned_target: bool
    bleed_applied: bool
    stamina_recovered: int
    message: str


class CombatEngine:
    """Resolves attacks between fighters."""

    @staticmethod
    def execute_move(
        attacker: "Fighter",
        defender: "Fighter",
        move: Move,
        *,
        attacker_item_bonus: int = 0,
    ) -> CombatResult:
        """Execute *move* from *attacker* against *defender*. Returns a CombatResult."""

        # -- Trash Talk: recover stamina instead of attacking ----------------
        if move is TRASH_TALK:
            recovery = random.randint(10, 20)
            attacker.stamina = min(attacker.max_stamina, attacker.stamina + recovery)
            msg = f"{attacker.name} talks smack and catches their breath! (+{recovery} stamina)"
            return CombatResult(
                attacker.name, defender.name, move,
                hit=True, damage_dealt=0, was_blocked=False,
                stunned_target=False, bleed_applied=False,
                stamina_recovered=recovery, message=msg,
            )

        # -- Stamina check ---------------------------------------------------
        if attacker.stamina < move.stamina_cost:
            msg = f"{attacker.name} is too tired to use {move.name}!"
            return CombatResult(
                attacker.name, defender.name, move,
                hit=False, damage_dealt=0, was_blocked=False,
                stunned_target=False, bleed_applied=False,
                stamina_recovered=0, message=msg,
            )

        attacker.stamina -= move.stamina_cost

        # -- Accuracy roll ---------------------------------------------------
        if random.random() > move.accuracy:
            msg = f"{attacker.name} tries {move.name} but misses!"
            return CombatResult(
                attacker.name, defender.name, move,
                hit=False, damage_dealt=0, was_blocked=False,
                stunned_target=False, bleed_applied=False,
                stamina_recovered=0, message=msg,
            )

        # -- Damage calculation ----------------------------------------------
        base_dmg = move.damage + attacker_item_bonus
        # add some variance
        dmg = max(1, base_dmg + random.randint(-3, 3))

        was_blocked = defender.is_blocking
        if was_blocked:
            dmg = max(1, dmg // 2)
            defender.is_blocking = False

        defender.hp = max(0, defender.hp - dmg)

        # -- Stun ------------------------------------------------------------
        stunned = False
        if move.stun_chance > 0 and random.random() < move.stun_chance:
            defender.stunned_turns = 1
            stunned = True

        # -- Bleed -----------------------------------------------------------
        bleed = False
        if move.bleed_damage > 0:
            defender.status_effects.append(
                StatusEffect("Burn/Bleed", move.bleed_damage, 3)
            )
            bleed = True

        # -- Build message ---------------------------------------------------
        parts = [f"{attacker.name} lands {move.name} on {defender.name} for {dmg} damage!"]
        if was_blocked:
            parts.append(f"({defender.name} blocked — damage halved!)")
        if stunned:
            parts.append(f"{defender.name} is STUNNED!")
        if bleed:
            parts.append(f"{defender.name} is bleeding/burning!")
        msg = " ".join(parts)

        return CombatResult(
            attacker.name, defender.name, move,
            hit=True, damage_dealt=dmg, was_blocked=was_blocked,
            stunned_target=stunned, bleed_applied=bleed,
            stamina_recovered=0, message=msg,
        )

    @staticmethod
    def process_status_effects(fighter: "Fighter") -> list[str]:
        """Tick all status effects on *fighter*. Returns log messages."""
        msgs: list[str] = []
        remaining: list[StatusEffect] = []
        for eff in fighter.status_effects:
            fighter.hp = max(0, fighter.hp - eff.damage_per_turn)
            msgs.append(
                f"{fighter.name} takes {eff.damage_per_turn} {eff.name} damage! "
                f"(HP: {fighter.hp})"
            )
            eff.turns_remaining -= 1
            if eff.turns_remaining > 0:
                remaining.append(eff)
        fighter.status_effects = remaining
        return msgs

    @staticmethod
    def apply_stamina_regen(fighter: "Fighter", amount: int = 5) -> None:
        """Small passive stamina regen each turn."""
        fighter.stamina = min(fighter.max_stamina, fighter.stamina + amount)


@dataclass
class Fighter:
    """Runtime combat state for any character."""
    name: str
    hp: int
    max_hp: int
    stamina: int
    max_stamina: int
    moves: list[Move]
    is_player: bool = False
    is_blocking: bool = False
    stunned_turns: int = 0
    status_effects: list[StatusEffect] = field(default_factory=list)
    item_damage_bonus: int = 0
    defense_bonus: int = 0
    title: str = ""

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def choose_ai_move(self, opponents: list["Fighter"]) -> tuple[Move, "Fighter"]:
        """Simple AI: pick a random available move and a random living target."""
        affordable = [m for m in self.moves if m.stamina_cost <= self.stamina and m is not BLOCK]
        if not affordable:
            return TRASH_TALK, random.choice(opponents)
        move = random.choice(affordable)
        target = random.choice(opponents)
        return move, target
