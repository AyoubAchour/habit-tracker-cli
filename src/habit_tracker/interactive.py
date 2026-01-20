"""Interactive guided mode for Habit Tracker CLI."""

from __future__ import annotations

import os
import shlex
from pathlib import Path
from typing import Iterable, Optional

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings

from habit_tracker import storage, ui


COMMANDS = [
    "add",
    "log",
    "list",
    "stats",
    "export",
    "interactive",
    "palette",
    "help",
    "exit",
    "quit",
]

PALETTE_ITEMS = [
    ("add", "Add habit"),
    ("log", "Log habit"),
    ("list", "List habits"),
    ("stats", "View stats"),
    ("export", "Export to CSV"),
    ("help", "Help"),
    ("exit", "Exit"),
]


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        return value[1:-1]
    return value


def _split_command(line: str) -> tuple[str, list[str]]:
    parts = shlex.split(line, posix=os.name != "nt")
    parts = [_strip_quotes(part) for part in parts]
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]


def _extract_option(args: list[str], flags: tuple[str, ...]) -> tuple[Optional[str], list[str]]:
    if not args:
        return None, args
    remaining: list[str] = []
    value: Optional[str] = None
    skip = False
    for index, arg in enumerate(args):
        if skip:
            skip = False
            continue
        if arg in flags and index + 1 < len(args):
            value = args[index + 1]
            skip = True
            continue
        remaining.append(arg)
    return value, remaining


def _prompt(session: Optional[PromptSession], label: str) -> Optional[str]:
    if session is None:
        return None
    value = session.prompt(f"{label}: ")
    return value.strip() if value else None


def _handle_command(db_path: str, cmd: str, args: list[str], session: Optional[PromptSession]) -> bool:
    if cmd == "palette":
        if session is None:
            ui.print_info("Command palette is only available in interactive mode.")
            return True
        _show_palette(db_path, session)
        return True
    if cmd in ("exit", "quit"):
        ui.print_info("Goodbye!")
        return False
    if cmd == "help":
        ui.print_info(
            "Commands: add, log, list, stats, export, palette, help, exit\n"
            "Examples:\n"
            "  add \"Read\" --description \"10 pages\"\n"
            "  log \"Read\" --date 2026-01-20\n"
            "  list\n"
            "  stats\n"
            "  export habits.csv"
        )
        return True

    if cmd == "add":
        description, remaining = _extract_option(args, ("-d", "--description"))
        name = " ".join(remaining).strip()
        if not name:
            name = _prompt(session, "Habit name") or ""
        if description is None:
            description = _prompt(session, "Description") or ""
        if not name:
            ui.print_error("Habit name is required.")
            return True
        try:
            habit_id = storage.add_habit(db_path, name, description or "")
            ui.print_success(f"Added habit '{name}' (id: {habit_id}).")
        except Exception as exc:  # noqa: BLE001
            ui.print_error(str(exc))
        return True

    if cmd == "log":
        date_value, remaining = _extract_option(args, ("--date",))
        name = " ".join(remaining).strip()
        if not name:
            name = _prompt(session, "Habit name") or ""
        if not date_value:
            date_value = _prompt(session, "Date (YYYY-MM-DD, optional)") or None
        if not name:
            ui.print_error("Habit name is required.")
            return True
        try:
            storage.log_habit(db_path, name, date_value or None)
            date_msg = date_value or "today"
            ui.print_success(f"Logged '{name}' for {date_msg}.")
        except Exception as exc:  # noqa: BLE001
            ui.print_error(str(exc))
        return True

    if cmd == "list":
        if args:
            ui.print_error("The 'list' command does not take arguments.")
            return True
        habits = storage.list_habits(db_path)
        ui.print_habits(habits)
        return True

    if cmd == "stats":
        if args:
            ui.print_error("The 'stats' command does not take arguments.")
            return True
        stats = storage.get_stats(db_path)
        ui.print_stats(stats)
        return True

    if cmd == "export":
        output = " ".join(args).strip()
        if not output:
            output = _prompt(session, "Output CSV path") or ""
        if not output:
            ui.print_error("Output path is required.")
            return True
        try:
            count = storage.export_csv(db_path, output)
            ui.print_success(f"Exported {count} log entries to {output}.")
        except Exception as exc:  # noqa: BLE001
            ui.print_error(str(exc))
        return True

    ui.print_error("Unknown command. Type 'help' for available commands.")
    return True


def _show_palette(db_path: str, session: PromptSession) -> None:
    try:
        from prompt_toolkit.shortcuts.dialogs import radiolist_dialog
    except Exception as exc:  # noqa: BLE001
        ui.print_error(f"Command palette unavailable: {exc}")
        return

    result = radiolist_dialog(
        title="Command Palette",
        text="Select a command",
        values=PALETTE_ITEMS,
    ).run()

    if result:
        _handle_command(db_path, result, [], session)


def run_interactive(db_path: str, input_lines: Optional[Iterable[str]] = None) -> None:
    ui.print_banner()
    ui.print_info("Interactive Mode. Type 'help' for commands. Press Ctrl+P for palette.")

    if input_lines is not None:
        for line in input_lines:
            cmd, args = _split_command(line)
            if not cmd:
                continue
            if not _handle_command(db_path, cmd, args, None):
                break
        return

    history_path = Path(".habit_tracker_history")
    bindings = KeyBindings()

    @bindings.add("c-p")
    def _open_palette(event) -> None:  # type: ignore[no-untyped-def]
        _show_palette(db_path, session)

    session = PromptSession(
        completer=WordCompleter(COMMANDS, ignore_case=True),
        history=FileHistory(str(history_path)),
        key_bindings=bindings,
    )

    while True:
        try:
            line = session.prompt("habit> ")
        except (EOFError, KeyboardInterrupt):
            ui.print_info("Goodbye!")
            break
        cmd, args = _split_command(line)
        if not cmd:
            continue
        if not _handle_command(db_path, cmd, args, session):
            break
