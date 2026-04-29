# Task Manager CLI Application

A terminal-based task manager written in Python. Supports full CRUD,
priority-based filtering, due-date tracking, and persistent storage in
SQLite. Layered using OOP with a clean separation between the database
layer, the business logic, and the CLI.

## Features

- **CRUD operations** — add, list, view, update, complete, and delete tasks
- **Priority filtering** — `low`, `medium`, `high`
- **Due-date tracking** — sort by due date; flag overdue tasks
- **Persistent SQLite storage** — survives across runs, no external DB needed
- **OOP design** — `Task` model, `TaskRepository` (db layer), `TaskManager`
  (business logic), `TaskCLI` (presentation)
- **Zero external dependencies** — pure stdlib, runs on any machine with
  Python 3.9+

## Project Structure

```
task-manager-cli/
├── README.md
├── requirements.txt        # empty — pure stdlib
├── .gitignore
├── LICENSE
├── main.py                 # entry point
├── src/
│   ├── __init__.py
│   ├── models.py           # Task dataclass + Priority/Status enums
│   ├── database.py         # TaskRepository (SQLite)
│   ├── manager.py          # TaskManager (business logic)
│   └── cli.py              # TaskCLI (argparse-driven)
└── tests/
    └── test_manager.py
```

## Quickstart

```bash
git clone https://github.com/<your-username>/task-manager-cli.git
cd task-manager-cli
python main.py --help
```

## Usage

```bash
# Add a task
python main.py add "Finish ML homework" --priority high --due 2026-05-10

# List all open tasks
python main.py list

# Filter by priority
python main.py list --priority high

# Show only overdue tasks
python main.py list --overdue

# Mark a task complete
python main.py complete 3

# Update a task
python main.py update 3 --title "Finish ML homework (revised)" --due 2026-05-12

# Delete a task
python main.py delete 3

# Show full details of one task
python main.py show 3
```

By default the database lives at `tasks.db` in the project root. Override
with `--db /path/to/other.db` on any subcommand.

## Running Tests

```bash
python -m unittest discover tests
```

## License

MIT — see `LICENSE`.
