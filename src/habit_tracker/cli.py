"""Command-line interface for Habit Tracker CLI."""

from __future__ import annotations

import typer

from habit_tracker import interactive, storage, ui


DEFAULT_DB = "habit_tracker.db"

app = typer.Typer(
    help="Track habits from the terminal using a local SQLite database.",
    add_completion=True,
)


@app.callback()
def main(
    ctx: typer.Context,
    db: str = typer.Option(
        DEFAULT_DB,
        "--db",
        help="Path to the SQLite database file (default: habit_tracker.db)",
    ),
) -> None:
    """Set global options for the CLI."""
    ctx.ensure_object(dict)
    ctx.obj["db"] = db


@app.command()
def add(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Habit name"),
    description: str = typer.Option("", "-d", "--description", help="Habit description"),
) -> None:
    """Add a new habit."""
    db_path = ctx.obj["db"]
    try:
        habit_id = storage.add_habit(db_path, name, description)
        ui.print_success(f"Added habit '{name}' (id: {habit_id}).")
    except Exception as exc:  # noqa: BLE001
        ui.print_error(str(exc))
        raise typer.Exit(code=1)


@app.command()
def log(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Habit name"),
    date: str | None = typer.Option(None, "--date", help="Date in YYYY-MM-DD format"),
) -> None:
    """Log a habit for a date (defaults to today)."""
    db_path = ctx.obj["db"]
    try:
        storage.log_habit(db_path, name, date)
        date_msg = date or "today"
        ui.print_success(f"Logged '{name}' for {date_msg}.")
    except Exception as exc:  # noqa: BLE001
        ui.print_error(str(exc))
        raise typer.Exit(code=1)


@app.command(name="list")
def list_habits(ctx: typer.Context) -> None:
    """List habits."""
    db_path = ctx.obj["db"]
    try:
        habits = storage.list_habits(db_path)
        ui.print_habits(habits)
    except Exception as exc:  # noqa: BLE001
        ui.print_error(str(exc))
        raise typer.Exit(code=1)


@app.command()
def stats(ctx: typer.Context) -> None:
    """Show summary stats."""
    db_path = ctx.obj["db"]
    try:
        stats_data = storage.get_stats(db_path)
        ui.print_stats(stats_data)
    except Exception as exc:  # noqa: BLE001
        ui.print_error(str(exc))
        raise typer.Exit(code=1)


@app.command()
def export(
    ctx: typer.Context,
    output: str = typer.Argument(..., help="Output CSV path"),
) -> None:
    """Export habit logs to CSV."""
    db_path = ctx.obj["db"]
    try:
        count = storage.export_csv(db_path, output)
        ui.print_success(f"Exported {count} log entries to {output}.")
    except Exception as exc:  # noqa: BLE001
        ui.print_error(str(exc))
        raise typer.Exit(code=1)


@app.command("interactive")
def interactive_mode(ctx: typer.Context) -> None:
    """Launch interactive guided mode."""
    db_path = ctx.obj["db"]
    interactive.run_interactive(db_path)


def entrypoint() -> None:
    app()


if __name__ == "__main__":
    entrypoint()
