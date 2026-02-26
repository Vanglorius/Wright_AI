"""Main game loop for Big Mama's Pancake House."""

from __future__ import annotations

import random
import sys

from pancake_house.core.combat import CombatEngine, Fighter, StatusEffect
from pancake_house.core.moves import Move, BLOCK, TRASH_TALK, get_available_moves
from pancake_house.core.rounds import (
    Round, RoundType, TOTAL_ROUNDS, FREE_FOR_ALL_ROUND, BOSS_ROUND,
    generate_round, create_player, scale_player_for_round,
)
from pancake_house.items.inventory import Item, ItemType, get_random_item, get_random_environmental
from pancake_house.ui.display import (
    clear_screen, print_banner, print_separator,
    display_fighter_status, display_combat_header,
    display_move_menu, display_target_menu,
    display_round_intro, display_round_result,
    display_victory, display_defeat, prompt_input,
    RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, BOLD, DIM, RESET,
)


# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------

def get_player_action(
    player: Fighter,
    items: list[Item],
    env_items: list[Item],
    enemies: list[Fighter],
) -> tuple[str, Move | Item | None, Fighter | None]:
    """Prompt the player for an action. Returns (action_type, action, target)."""

    living_enemies = [e for e in enemies if e.alive]
    display_move_menu(player.moves, items, env_items)

    total_options = len(player.moves) + len(items) + len(env_items)

    while True:
        choice = prompt_input("Choose action (number or B to Block)")

        if choice.upper() == "B":
            player.is_blocking = True
            return "block", BLOCK, None

        try:
            idx = int(choice)
        except ValueError:
            print(f"    {RED}Invalid input. Enter a number or B.{RESET}")
            continue

        if idx < 1 or idx > total_options:
            print(f"    {RED}Pick a number between 1 and {total_options}.{RESET}")
            continue

        # Determine what was selected
        if idx <= len(player.moves):
            selected_move = player.moves[idx - 1]
            target = _pick_target(selected_move, living_enemies)
            return "move", selected_move, target

        idx -= len(player.moves)
        if idx <= len(items):
            selected_item = items[idx - 1]
            return "item", selected_item, (living_enemies[0] if living_enemies else None)

        idx -= len(items)
        if idx <= len(env_items):
            selected_env = env_items[idx - 1]
            target = _pick_target_simple(living_enemies)
            return "env_item", selected_env, target

        print(f"    {RED}Invalid choice.{RESET}")


def _pick_target(move: Move, enemies: list[Fighter]) -> Fighter | None:
    if move.hits_all or not enemies:
        return None
    if len(enemies) == 1:
        return enemies[0]
    display_target_menu(enemies)
    while True:
        choice = prompt_input("Pick target")
        try:
            idx = int(choice)
            if 1 <= idx <= len(enemies):
                return enemies[idx - 1]
        except ValueError:
            pass
        print(f"    {RED}Pick a number between 1 and {len(enemies)}.{RESET}")


def _pick_target_simple(enemies: list[Fighter]) -> Fighter | None:
    if not enemies:
        return None
    if len(enemies) == 1:
        return enemies[0]
    display_target_menu(enemies)
    while True:
        choice = prompt_input("Pick target")
        try:
            idx = int(choice)
            if 1 <= idx <= len(enemies):
                return enemies[idx - 1]
        except ValueError:
            pass
        print(f"    {RED}Pick a number between 1 and {len(enemies)}.{RESET}")


# ---------------------------------------------------------------------------
# Item usage
# ---------------------------------------------------------------------------

def use_item(item: Item, player: Fighter, target: Fighter | None) -> str:
    """Apply an item's effects. Returns a description."""
    messages: list[str] = []

    if item.item_type == ItemType.HEALING:
        old_hp = player.hp
        player.hp = min(player.max_hp, player.hp + item.heal_amount)
        healed = player.hp - old_hp
        messages.append(f"{player.name} eats {item.name}! (+{healed} HP)")

    elif item.item_type == ItemType.BUFF:
        if item.stamina_restore > 0:
            old_sp = player.stamina
            player.stamina = min(player.max_stamina, player.stamina + item.stamina_restore)
            restored = player.stamina - old_sp
            messages.append(f"{player.name} uses {item.name}! (+{restored} Stamina)")
        if item.defense_bonus > 0:
            player.defense_bonus += item.defense_bonus
            messages.append(f"+{item.defense_bonus} defense this round!")

    elif item.item_type in (ItemType.WEAPON, ItemType.ENVIRONMENTAL):
        if target and target.alive:
            dmg = item.damage_bonus + random.randint(-2, 2)
            dmg = max(1, dmg)
            target.hp = max(0, target.hp - dmg)
            messages.append(f"{player.name} uses {item.name} on {target.name} for {dmg} damage!")
            if item.burn_damage > 0:
                target.status_effects.append(
                    StatusEffect("Burn", item.burn_damage, 3)
                )
                messages.append(f"{target.name} is BURNING!")
            if item.stun_chance > 0 and random.random() < item.stun_chance:
                target.stunned_turns = 1
                messages.append(f"{target.name} is STUNNED!")
        else:
            messages.append(f"{player.name} swings {item.name} at the air!")

    item.uses -= 1
    return " ".join(messages)


# ---------------------------------------------------------------------------
# Core combat loop
# ---------------------------------------------------------------------------

def run_combat(
    player: Fighter,
    enemies: list[Fighter],
    env_items: list[Item],
    round_num: int,
    round_type: RoundType,
) -> bool:
    """Run the combat for a single round. Returns True if the player wins."""

    player_items: list[Item] = []
    # Give the player 1-2 random items per round
    item_tier = (round_num + 1) // 2
    for _ in range(random.randint(1, 2)):
        player_items.append(get_random_item(max_tier=item_tier))

    turn = 0
    round_type_labels = {
        RoundType.FIGHT_1V1: "1 v 1",
        RoundType.FIGHT_1V_MANY: "1 v MANY",
        RoundType.FREE_FOR_ALL: "FREE FOR ALL",
        RoundType.BOSS_FIGHT: "BOSS FIGHT — BIG MAMA",
    }

    while player.alive and any(e.alive for e in enemies):
        turn += 1
        living_enemies = [e for e in enemies if e.alive]

        display_combat_header(
            player, living_enemies, round_num,
            round_type_labels.get(round_type, "FIGHT"),
        )

        # --- Player turn ---
        if player.stunned_turns > 0:
            print(f"  {RED}{BOLD}{player.name} is stunned and can't act!{RESET}")
            player.stunned_turns -= 1
        else:
            action_type, action, target = get_player_action(
                player, player_items, env_items, living_enemies,
            )

            if action_type == "block":
                print(f"\n  {BLUE}{player.name} braces for impact!{RESET}")
            elif action_type == "move" and isinstance(action, Move):
                if action.hits_all:
                    for enemy in living_enemies:
                        result = CombatEngine.execute_move(player, enemy, action)
                        print(f"  {result.message}")
                else:
                    if target is None:
                        target = living_enemies[0]
                    result = CombatEngine.execute_move(player, target, action)
                    print(f"  {result.message}")
            elif action_type in ("item", "env_item") and isinstance(action, Item):
                msg = use_item(action, player, target)
                print(f"  {GREEN}{msg}{RESET}")
                # Remove used-up items
                if action.uses <= 0:
                    if action in player_items:
                        player_items.remove(action)
                    if action in env_items:
                        env_items.remove(action)

        # --- Process player status effects ---
        for msg in CombatEngine.process_status_effects(player):
            print(f"  {RED}{msg}{RESET}")
        if not player.alive:
            break

        # --- Enemy turns ---
        for enemy in living_enemies:
            if not enemy.alive:
                continue
            if enemy.stunned_turns > 0:
                print(f"  {YELLOW}{enemy.name} is stunned and can't act!{RESET}")
                enemy.stunned_turns -= 1
                continue

            # AI picks a move
            if round_type == RoundType.FREE_FOR_ALL:
                # In free-for-all, enemies may attack each other too
                potential_targets = [player] + [e for e in living_enemies if e is not enemy and e.alive]
            else:
                potential_targets = [player]

            move, ai_target = enemy.choose_ai_move(potential_targets)
            result = CombatEngine.execute_move(enemy, ai_target, move)
            print(f"  {result.message}")

            # Process enemy status effects
            for msg in CombatEngine.process_status_effects(enemy):
                print(f"  {DIM}{msg}{RESET}")

        # --- Passive stamina regen ---
        CombatEngine.apply_stamina_regen(player)
        for enemy in enemies:
            if enemy.alive:
                CombatEngine.apply_stamina_regen(enemy)

        # --- Random item drop chance (10%) ---
        if random.random() < 0.10 and len(player_items) < 5:
            new_item = get_random_item(max_tier=item_tier)
            player_items.append(new_item)
            print(f"\n  {GREEN}>>> You spot a {new_item.name} on the ground! Added to inventory. <<<{RESET}")

        print()
        prompt_input("Press Enter to continue")

    return player.alive


# ---------------------------------------------------------------------------
# Main game flow
# ---------------------------------------------------------------------------

def run_game() -> None:
    """Entry point for the full game."""
    clear_screen()
    print_banner()
    print_separator()
    print(f"""
  {BOLD}Welcome to Big Mama's Pancake House.{RESET}

  It's 3 AM. You just wanted some pancakes.
  But the crowd is wild, the staff is wilder,
  and Big Mama doesn't tolerate weakness.

  Fight your way through {TOTAL_ROUNDS} rounds of chaos.
  Defeat Big Mama to become the {YELLOW}RULER OF PANCAKE HOUSE{RESET}.

  {DIM}Moves unlock as you progress. Items appear on the battlefield.
  Use the griddle, the deep fryer, and whatever you can grab.{RESET}
""")
    print_separator()

    name = prompt_input("Enter your fighter name")
    if not name:
        name = "Customer"

    player = create_player(name)
    used_npcs: set[str] = set()

    for round_num in range(1, TOTAL_ROUNDS + 1):
        # Scale player
        scale_player_for_round(player, round_num)

        # Generate round
        current_round = generate_round(round_num, used_npcs)

        # Intro
        display_round_intro(round_num, current_round.description)

        # Announce opponents
        for enemy in current_round.enemies:
            print(f"  {BOLD}{RED}{enemy.name}{RESET} — {enemy.title}")
            print(f"  {DIM}HP: {enemy.hp}  |  Stamina: {enemy.stamina}{RESET}")
            print()

        prompt_input("Press Enter to FIGHT")

        # Combat
        won = run_combat(
            player,
            current_round.enemies,
            current_round.environmental_items,
            round_num,
            current_round.round_type,
        )

        if not won:
            display_defeat()
            print(f"  {DIM}You were knocked out in Round {round_num}.{RESET}")
            print(f"  {DIM}Better luck next time.{RESET}\n")
            sys.exit(0)

        display_round_result(True, round_num)
        if round_num < TOTAL_ROUNDS:
            prompt_input("Press Enter to continue")

    # Player beat Big Mama!
    clear_screen()
    display_victory()
    print(f"  {BOLD}{player.name} fought through every round and defeated Big Mama!{RESET}")
    print(f"  {YELLOW}All hail the new RULER OF PANCAKE HOUSE!{RESET}\n")
