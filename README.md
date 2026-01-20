# Habit Tracker CLI

A simple, offline-first command-line tool to track habits, record daily logs, and export data to CSV.

## Overview

Habit Tracker CLI helps you build consistency by tracking habits from the terminal. It stores data locally in a SQLite database file and requires no internet connection or API keys.

## Features

- Add and manage habits.
- Log habits by date (defaults to today).
- List habits with log counts and last log date.
- View summary statistics.
- Export logs to CSV.

## Installation

1. Ensure Python 3.11+ is installed.
2. Clone the repository.
3. From the project directory, run the CLI with Python:

## Quickstart

```bash
python -m habit_tracker.cli add "Drink Water" --description "8 glasses a day"
python -m habit_tracker.cli log "Drink Water"
python -m habit_tracker.cli list
python -m habit_tracker.cli stats
python -m habit_tracker.cli export habits.csv
```

## Interactive Mode

Launch a guided prompt with autocompletion:

```bash
habit-tracker interactive
```

Tips:

- Press Ctrl+P to open the command palette.
- Type `help` to see all commands.

Example session commands:

```text
add "Read" --description "10 pages"
log "Read" --date 2026-01-20
list
stats
export habits.csv
exit
```

## Commands

### Add a habit

```bash
python -m habit_tracker.cli add "Read" --description "Read 10 pages"
```

### Log a habit

```bash
python -m habit_tracker.cli log "Read" --date 2026-01-20
```

### List habits

```bash
python -m habit_tracker.cli list
```

### View stats

```bash
python -m habit_tracker.cli stats
```

### Export to CSV

```bash
python -m habit_tracker.cli export export.csv
```

## Data Storage

By default, the database file is created in the current working directory as `habit_tracker.db`. You can override the location using `--db`:

```bash
python -m habit_tracker.cli --db C:\path\to\habits.db list
```

## Testing

Run unit tests with:

```bash
python -m unittest discover -s tests -v
```

## Troubleshooting

- If colors don't render in your terminal, try running in Windows Terminal or PowerShell 7+.
- If you see encoding issues, ensure your console uses UTF-8 (chcp 65001).

## License

This project is licensed under the MIT License. See the LICENSE file for details.