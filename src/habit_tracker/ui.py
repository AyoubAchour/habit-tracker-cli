"""UI helpers for styled CLI output using Rich."""

from __future__ import annotations

from typing import Any, Iterable

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


console = Console(force_terminal=False, color_system=None, highlight=False)


def print_banner() -> None:
    title = Text("Habit Tracker", style="bold magenta")
    subtitle = Text("Stay consistent, one day at a time.", style="dim")
    panel = Panel(Group(title, subtitle), border_style="magenta", padding=(1, 2))
    console.print(panel)


def print_error(message: str) -> None:
    panel = Panel(Text(message, style="bold red"), title="Error", border_style="red")
    console.print(panel)


def print_success(message: str) -> None:
    panel = Panel(Text(message, style="bold green"), title="Success", border_style="green")
    console.print(panel)


def print_info(message: str) -> None:
    panel = Panel(Text(message, style="bold cyan"), title="Info", border_style="cyan")
    console.print(panel)


def render_habits_table(habits: Iterable[dict[str, Any]]) -> Table:
    table = Table(title="Habits", box=box.SIMPLE_HEAVY)
    table.add_column("Habit", style="bold")
    table.add_column("Description")
    table.add_column("Logs", justify="right")
    table.add_column("Last Log")

    for habit in habits:
        last_log = habit["last_log_date"] or "-"
        table.add_row(
            habit["name"],
            habit["description"],
            str(habit["total_logs"]),
            last_log,
        )

    return table


def print_habits(habits: Iterable[dict[str, Any]]) -> None:
    habits = list(habits)
    if not habits:
        print_info("No habits found. Add one with: habit-tracker add \"Habit Name\"")
        return
    console.print(render_habits_table(habits))


def render_stats_panel(stats: dict[str, Any]) -> Panel:
    summary = Table.grid(padding=(0, 2))
    summary.add_column(justify="right", style="bold")
    summary.add_column()
    summary.add_row("Total habits", str(stats["total_habits"]))
    summary.add_row("Total logs", str(stats["total_logs"]))
    if stats.get("top_habit"):
        top = stats["top_habit"]
        summary.add_row("Top habit", f"{top['name']} ({top['logs']} logs)")

    habit_stats = stats.get("habit_stats", [])
    if habit_stats:
        per_table = Table(title="Per-habit stats", box=box.SIMPLE)
        per_table.add_column("Habit", style="bold")
        per_table.add_column("Logs", justify="right")
        per_table.add_column("Last log")
        for item in habit_stats:
            last_log = item["last_log_date"] or "-"
            per_table.add_row(item["name"], str(item["logs"]), last_log)
        content = Group(summary, per_table)
    else:
        content = summary

    return Panel(content, title="Stats", border_style="cyan")


def print_stats(stats: dict[str, Any]) -> None:
    console.print(render_stats_panel(stats))
