"""Terminal display helpers for Big Mama's Pancake House."""

from __future__ import annotations

import os
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pancake_house.core.combat import Fighter
    from pancake_house.items.inventory import Item

# ANSI colours
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_banner() -> None:
    banner = rf"""
{YELLOW}{BOLD}
  ____  _          __  __                       _
 | __ )(_) __ _   |  \/  | __ _ _ __ ___   __ _( )___
 |  _ \| |/ _` |  | |\/| |/ _` | '_ ` _ \ / _` |// __|
 | |_) | | (_| |  | |  | | (_| | | | | | | (_| | \__ \
 |____/|_|\__, |  |_|  |_|\__,_|_| |_| |_|\__,_| |___/
          |___/
  ____                        _          _   _
 |  _ \ __ _ _ __   ___ __ _| | _____  | | | | ___  _   _ ___  ___
 | |_) / _` | '_ \ / __/ _` | |/ / _ \ | |_| |/ _ \| | | / __|/ _ \
 |  __/ (_| | | | | (_| (_| |   <  __/ |  _  | (_) | |_| \__ \  __/
 |_|   \__,_|_| |_|\___\__,_|_|\_\___| |_| |_|\___/ \__,_|___/\___|
{RESET}
{DIM}  "You came for the pancakes. You'll stay for the FIGHT."{RESET}
"""
    print(banner)


def print_separator(char: str = "=", width: int = 60) -> None:
    print(f"{DIM}{char * width}{RESET}")


def hp_bar(current: int, maximum: int, length: int = 20) -> str:
    """Render a coloured HP bar."""
    ratio = max(0, current / maximum) if maximum > 0 else 0
    filled = int(ratio * length)
    empty = length - filled
    if ratio > 0.6:
        colour = GREEN
    elif ratio > 0.3:
        colour = YELLOW
    else:
        colour = RED
    return f"{colour}[{'█' * filled}{'░' * empty}]{RESET} {current}/{maximum}"


def stamina_bar(current: int, maximum: int, length: int = 15) -> str:
    ratio = max(0, current / maximum) if maximum > 0 else 0
    filled = int(ratio * length)
    empty = length - filled
    return f"{CYAN}[{'▓' * filled}{'░' * empty}]{RESET} {current}/{maximum}"


def display_fighter_status(fighter: "Fighter", label: str = "") -> None:
    tag = label or fighter.name
    title_str = f" ({fighter.title})" if fighter.title else ""
    print(f"  {BOLD}{tag}{title_str}{RESET}")
    print(f"    HP:      {hp_bar(fighter.hp, fighter.max_hp)}")
    print(f"    Stamina: {stamina_bar(fighter.stamina, fighter.max_stamina)}")
    if fighter.status_effects:
        effects = ", ".join(
            f"{e.name} ({e.turns_remaining}t)" for e in fighter.status_effects
        )
        print(f"    Effects: {RED}{effects}{RESET}")
    if fighter.stunned_turns > 0:
        print(f"    {RED}{BOLD}*** STUNNED ***{RESET}")


def display_combat_header(
    player: "Fighter",
    enemies: list["Fighter"],
    round_num: int,
    round_type_label: str,
) -> None:
    print()
    print_separator("~")
    print(f"  {BOLD}{MAGENTA}ROUND {round_num} — {round_type_label}{RESET}")
    print_separator("~")
    print()
    display_fighter_status(player, label=f">> {player.name} (YOU)")
    print()
    for enemy in enemies:
        if enemy.alive:
            display_fighter_status(enemy, label=f"   {enemy.name}")
    print()
    print_separator("-")


def display_move_menu(
    moves: list,
    items: list["Item"],
    env_items: list["Item"],
) -> None:
    """Print the action menu for the player."""
    print(f"\n  {BOLD}MOVES:{RESET}")
    for i, move in enumerate(moves, 1):
        cost_str = f"[{move.stamina_cost} SP]" if move.stamina_cost > 0 else "[free]"
        dmg_str = f"{move.damage} dmg" if move.damage > 0 else ""
        extras = []
        if move.stun_chance > 0:
            extras.append(f"stun {int(move.stun_chance * 100)}%")
        if move.bleed_damage > 0:
            extras.append(f"burn {move.bleed_damage}/t")
        if move.hits_all:
            extras.append("AoE")
        extra_str = f" ({', '.join(extras)})" if extras else ""
        acc_str = f"{int(move.accuracy * 100)}% acc"
        print(
            f"    {YELLOW}{i:>2}.{RESET} {move.name:<22} "
            f"{DIM}{cost_str:<10} {dmg_str:<8} {acc_str:<8}{extra_str}{RESET}"
        )

    offset = len(moves)

    if items:
        print(f"\n  {BOLD}ITEMS:{RESET}")
        for i, item in enumerate(items, offset + 1):
            detail = ""
            if item.damage_bonus:
                detail += f"+{item.damage_bonus} dmg "
            if item.heal_amount:
                detail += f"+{item.heal_amount} HP "
            if item.stamina_restore:
                detail += f"+{item.stamina_restore} SP "
            uses_str = f"[{item.uses} use{'s' if item.uses != 1 else ''}]"
            print(
                f"    {GREEN}{i:>2}.{RESET} {item.name:<22} "
                f"{DIM}{uses_str:<12} {detail}{RESET}"
            )
        offset += len(items)

    if env_items:
        print(f"\n  {BOLD}ENVIRONMENT:{RESET}")
        for i, item in enumerate(env_items, offset + 1):
            detail = f"+{item.damage_bonus} dmg"
            if item.burn_damage:
                detail += f" +{item.burn_damage} burn/t"
            if item.stun_chance:
                detail += f" stun {int(item.stun_chance * 100)}%"
            print(
                f"    {MAGENTA}{i:>2}.{RESET} {item.name:<22} "
                f"{DIM}[1 use]  {detail}{RESET}"
            )

    print(f"\n    {BLUE} B.{RESET} Block (halves next incoming damage)")
    print()


def display_target_menu(enemies: list["Fighter"]) -> None:
    print(f"\n  {BOLD}TARGET:{RESET}")
    for i, enemy in enumerate(enemies, 1):
        alive_str = f"HP: {enemy.hp}/{enemy.max_hp}" if enemy.alive else f"{RED}DEFEATED{RESET}"
        print(f"    {YELLOW}{i}.{RESET} {enemy.name} — {alive_str}")
    print()


def display_round_intro(round_num: int, description: str) -> None:
    clear_screen()
    print_banner()
    print_separator("=")
    print(f"  {BOLD}{MAGENTA}>>> ROUND {round_num} <<<{RESET}")
    print()
    print(f"  {DIM}{description}{RESET}")
    print()
    print_separator("=")
    print()


def display_victory() -> None:
    print(f"""
{GREEN}{BOLD}
  ██╗   ██╗██╗ ██████╗████████╗ ██████╗ ██████╗ ██╗   ██╗██╗
  ██║   ██║██║██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗╚██╗ ██╔╝██║
  ██║   ██║██║██║        ██║   ██║   ██║██████╔╝ ╚████╔╝ ██║
  ╚██╗ ██╔╝██║██║        ██║   ██║   ██║██╔══██╗  ╚██╔╝  ╚═╝
   ╚████╔╝ ██║╚██████╗   ██║   ╚██████╔╝██║  ██║   ██║   ██╗
    ╚═══╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝
{RESET}
  {YELLOW}You are the RULER OF PANCAKE HOUSE!{RESET}
  {DIM}Big Mama respects you. Free pancakes for life.{RESET}
""")


def display_defeat() -> None:
    print(f"""
{RED}{BOLD}
   ██████╗  █████╗ ███╗   ███╗███████╗     ██████╗ ██╗   ██╗███████╗██████╗
  ██╔════╝ ██╔══██╗████╗ ████║██╔════╝    ██╔═══██╗██║   ██║██╔════╝██╔══██╗
  ██║  ███╗███████║██╔████╔██║█████╗      ██║   ██║██║   ██║█████╗  ██████╔╝
  ██║   ██║██╔══██║██║╚██╔╝██║██╔══╝      ██║   ██║╚██╗ ██╔╝██╔══╝  ██╔══██╗
  ╚██████╔╝██║  ██║██║ ╚═╝ ██║███████╗    ╚██████╔╝ ╚████╔╝ ███████╗██║  ██║
   ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝     ╚═════╝   ╚═══╝  ╚══════╝╚═╝  ╚═╝
{RESET}
  {DIM}Big Mama shakes her head. "You ain't ready, baby."{RESET}
""")


def display_round_result(won: bool, round_num: int) -> None:
    if won:
        print(f"\n  {GREEN}{BOLD}*** ROUND {round_num} CLEAR! ***{RESET}")
        print(f"  {DIM}You catch your breath and prepare for the next challenger...{RESET}\n")
    else:
        display_defeat()


def prompt_input(prompt: str) -> str:
    """Get player input with styled prompt."""
    try:
        return input(f"  {CYAN}> {prompt}: {RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)
