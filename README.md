# Pac-Man AI Search & Exploration Simulator

A Python and Pygame simulation of an autonomous Pac-Man agent navigating partially observable grid mazes to locate food using uninformed search strategies, procedural maze generation, terminal ANSI color reporting, and 2D sprite animation.

# Pac-Man AI Search & Exploration Simulator

A Python and Pygame simulation of an autonomous Pac-Man agent navigating partially observable grid mazes to locate food using uninformed search strategies, procedural maze generation, terminal ANSI color reporting, and 2D sprite animation.

## Features

- **Search Algorithms (`algorithm.py`, `frontier.py`):**
  - **Depth-First Search — Generation Test (`DFS_G`):** Checks goal state upon node generation for immediate food detection.
  - **Depth-First Search — Expansion Test (`DFS_E`):** Evaluates goal state upon node expansion with full backtracking history.
  - **Uniform Cost Search (`UCS`):** Priority-ordered frontier expansion using configurable directional movement costs (`RIGHT`, `DOWN`, `LEFT`, `UP`) and automatic backtracking path reconstruction.
- **Procedural & File-Based Environments (`map.py`, `maze.py`):**
  - Load custom maps, initial coordinates, and directional movement costs from `inputs.txt`.
  - Generate randomized solvable mazes via depth-first recursive backtracker (`Maze`) with boundary repair.
- **Visualization & Telemetry (`animation.py`, `print.py`):**
  - Terminal ANSI-colored step-by-step action logs (`walked`, `visited`, `actions`) and ASCII map state dumps.
  - Interactive Pygame animations displaying the full maze, explored fog-of-war map (`?` cells), and animated Pac-Man sprite traversal (`R` to replay path, `Esc` to return to the CLI menu).

## Project Structure

```text
pacman-ai-search-simulator/
├── .gitignore
├── requirements.txt
├── README.md
└── src/
    ├── main.py                  # Interactive CLI entry point & simulation loop
    ├── algorithm.py             # DFS (generation/expansion) and UCS agent policies
    ├── frontier.py              # Frontier management, priority insertion, and backtracking
    ├── action.py                # Movement actions and coordinate transitions
    ├── status.py                # Grid cell state enum (EMPTY, FOOD, BLOCK)
    ├── map.py                   # File map loader & procedural maze builder
    ├── maze.py                  # Recursive backtracker maze generator
    ├── animation.py             # Pygame 2D maze and agent path animations
    ├── print.py                 # Colored console trace & ASCII map printer
    ├── color.py                 # ANSI & RGB color constants
    ├── inputs.txt               # Default 16x19 maze and directional cost configuration
    └── assets/
        ├── food.png
        ├── pacman_closed.png
        ├── pacman_half_open.png
        ├── pacman_fully_open.png
        └── question_mark.png
```

## Getting Started

### Prerequisites

- Python 3.10+ (uses structural `match` statements; tested on Python 3.14)
- `pygame-ce`

### Installation & Run

```bash
pip install -r requirements.txt
python src/main.py
```
