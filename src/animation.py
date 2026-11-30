"""Pygame visualizations for the Pac-Man AI search simulator.

Place this file at ``src/animation.py``.  It provides the two functions
imported by ``src/main.py``:

    show_map_animation(scheme)
    show_path_animation(scheme, walked, actions)

The renderer uses the optional sprite files in ``src/assets/`` and falls back
to simple vector drawings if an image is missing.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Iterable


# Colors are kept local so this module does not depend on the terminal-color
# helper in color.py.
BACKGROUND = (21, 24, 31)
PANEL = (31, 36, 46)
EMPTY = (238, 240, 244)
WALL = (48, 62, 82)
WALL_EDGE = (74, 91, 115)
UNKNOWN = (116, 126, 141)
GRID_LINE = (205, 211, 220)
PACMAN = (255, 207, 55)
FOOD = (242, 83, 91)
PATH = (35, 177, 195)
TEXT = (240, 243, 248)
SUBTLE_TEXT = (170, 180, 194)


def _get_pygame():
    """Import pygame lazily so the CLI can start before animation is selected."""
    try:
        import pygame
    except ImportError as exc:  # pragma: no cover - depends on local environment
        raise RuntimeError(
            "Pygame is required for the animations. Install it with "
            "'pip install -r requirements.txt' or 'pip install pygame'."
        ) from exc
    return pygame


def _value(cell: Any) -> str:
    """Return a map cell as a string, accepting Enum values as well."""
    return str(getattr(cell, "value", cell))


def _normalize_map(map_data: Iterable[Iterable[Any]]) -> list[list[str]]:
    grid = [[_value(cell) for cell in row] for row in map_data]
    if not grid or not grid[0]:
        raise ValueError("The map passed to the animation must not be empty.")

    # Pygame drawing expects a rectangular grid. Pad an unexpectedly short row
    # with unknown cells instead of crashing on malformed input.
    width = max(len(row) for row in grid)
    for row in grid:
        row.extend(["?"] * (width - len(row)))
    return grid


def _load_assets(pygame, cell_size: int) -> dict[str, Any]:
    assets_dir = Path(__file__).resolve().parent / "assets"
    image_names = {
        "food": "food.png",
        "pacman_closed": "pacman_closed.png",
        "pacman_half": "pacman_half_open.png",
        "pacman_open": "pacman_fully_open.png",
        "question": "question_mark.png",
    }
    assets: dict[str, Any] = {}
    sprite_size = max(8, int(cell_size * 0.82))

    for key, filename in image_names.items():
        path = assets_dir / filename
        if not path.is_file():
            continue
        try:
            image = pygame.image.load(str(path)).convert_alpha()
            assets[key] = pygame.transform.smoothscale(
                image, (sprite_size, sprite_size)
            )
        except (pygame.error, OSError):
            # Missing or unsupported artwork should not prevent the simulator
            # from displaying its map.
            continue
    return assets


def _window_size(rows: int, cols: int) -> tuple[int, int, int]:
    margin = 24
    header_height = 58
    footer_height = 38
    cell_size = int(min(46, 1040 / max(cols, 1), 680 / max(rows, 1)))
    cell_size = max(16, cell_size)
    width = cols * cell_size + margin * 2
    height = rows * cell_size + header_height + footer_height
    return width, height, cell_size


def _draw_pacman(
    surface,
    pygame,
    center: tuple[int, int],
    cell_size: int,
    assets: dict[str, Any],
    frame: int = 0,
    direction: tuple[int, int] = (0, 1),
) -> None:
    """Draw one Pac-Man frame, facing the direction of travel."""
    sprite_key = ("pacman_closed", "pacman_half", "pacman_open")[frame % 3]
    sprite = assets.get(sprite_key)

    dr, dc = direction
    angle = 0
    if (dr, dc) == (-1, 0):       # up
        angle = 90
    elif (dr, dc) == (1, 0):      # down
        angle = -90
    elif (dr, dc) == (0, -1):     # left
        angle = 180

    if sprite is not None:
        rotated = pygame.transform.rotate(sprite, angle)
        rect = rotated.get_rect(center=center)
        surface.blit(rotated, rect)
        return

    # Vector fallback: a yellow disc with a small animated mouth.
    radius = max(5, int(cell_size * 0.36))
    pygame.draw.circle(surface, PACMAN, center, radius)
    if frame % 3 != 0:
        dx, dy = dc, dr
        base = math.atan2(dy, dx)
        spread = 0.40 if frame % 3 == 1 else 0.68
        tip_radius = radius + 1
        p1 = (
            center[0] + int(math.cos(base - spread) * tip_radius),
            center[1] + int(math.sin(base - spread) * tip_radius),
        )
        p2 = (
            center[0] + int(math.cos(base + spread) * tip_radius),
            center[1] + int(math.sin(base + spread) * tip_radius),
        )
        pygame.draw.polygon(surface, EMPTY, [center, p1, p2])


def _draw_cell(surface, pygame, cell: str, rect, assets, frame: int,
               draw_map_agent: bool = True) -> None:
    x, y, width, height = rect
    if cell == "*":
        pygame.draw.rect(surface, WALL, rect, border_radius=5)
        pygame.draw.rect(surface, WALL_EDGE, rect, width=1, border_radius=5)
    elif cell == "?":
        pygame.draw.rect(surface, UNKNOWN, rect, border_radius=3)
        question = assets.get("question")
        if question is not None:
            image = pygame.transform.smoothscale(
                question, (max(8, int(width * 0.62)), max(8, int(height * 0.62)))
            )
            surface.blit(image, image.get_rect(center=(x + width // 2, y + height // 2)))
        else:
            # The question mark is deliberately simple to keep unknown cells
            # distinguishable even when the asset is not present.
            font = pygame.font.Font(None, max(16, int(height * 0.7)))
            mark = font.render("?", True, (248, 249, 252))
            surface.blit(mark, mark.get_rect(center=(x + width // 2, y + height // 2)))
    else:
        pygame.draw.rect(surface, EMPTY, rect, border_radius=3)
        if cell == "f":
            food = assets.get("food")
            if food is not None:
                surface.blit(food, food.get_rect(center=(x + width // 2, y + height // 2)))
            else:
                pygame.draw.circle(
                    surface, FOOD, (x + width // 2, y + height // 2),
                    max(3, int(width * 0.14)),
                )
        elif cell == "a" and draw_map_agent:
            _draw_pacman(
                surface, pygame, (x + width // 2, y + height // 2),
                width, assets, frame,
            )

    pygame.draw.rect(surface, GRID_LINE, rect, width=1, border_radius=3)


def _draw_map(surface, pygame, grid, assets, cell_size: int, frame: int,
              draw_map_agent: bool = True):
    margin = 24
    top = 58
    for row_index, row in enumerate(grid):
        for col_index, cell in enumerate(row):
            rect = (
                margin + col_index * cell_size,
                top + row_index * cell_size,
                cell_size,
                cell_size,
            )
            _draw_cell(surface, pygame, cell, rect, assets, frame, draw_map_agent)
    return margin, top


def _draw_header(surface, pygame, title: str, subtitle: str) -> None:
    title_font = pygame.font.Font(None, 31)
    subtitle_font = pygame.font.Font(None, 21)
    surface.blit(title_font.render(title, True, TEXT), (24, 12))
    surface.blit(subtitle_font.render(subtitle, True, SUBTLE_TEXT), (25, 37))


def show_map_animation(scheme) -> None:
    """Open a Pygame window showing the supplied maze/map.

    The Pac-Man sprite (the ``'a'`` cell) animates in place. Close the window
    or press Escape to return to the command-line menu.
    """
    pygame = _get_pygame()
    grid = _normalize_map(scheme)
    rows, cols = len(grid), len(grid[0])
    width, height, cell_size = _window_size(rows, cols)

    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Pac-Man AI Search Simulator — Map")
    clock = pygame.time.Clock()
    assets = _load_assets(pygame, cell_size)
    started_at = pygame.time.get_ticks()
    running = True

    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            elapsed = (pygame.time.get_ticks() - started_at) / 1000.0
            frame = int(elapsed * 5) % 3
            screen.fill(BACKGROUND)
            _draw_header(screen, pygame, "Maze map", "Press Esc or close this window to return")
            _draw_map(screen, pygame, grid, assets, cell_size, frame)
            pygame.display.flip()
            clock.tick(30)
    finally:
        pygame.quit()


def _as_position(position: Any) -> tuple[int, int] | None:
    try:
        row, col = position
        return int(row), int(col)
    except (TypeError, ValueError):
        return None


def _direction_between(a: tuple[int, int], b: tuple[int, int], fallback=(0, 1)):
    dr, dc = b[0] - a[0], b[1] - a[1]
    if dr == 0 and dc == 0:
        return fallback
    if abs(dr) >= abs(dc):
        return (1 if dr > 0 else -1, 0)
    return (0, 1 if dc > 0 else -1)


def _direction_from_action(action: Any) -> tuple[int, int] | None:
    if action is None:
        return None
    action_name = getattr(action, "name", "").upper()
    named = {
        "RIGHT": (0, 1),
        "LEFT": (0, -1),
        "UP": (-1, 0),
        "DOWN": (1, 0),
    }
    if action_name in named:
        return named[action_name]
    value = getattr(action, "value", action)
    try:
        dr, dc = value
        dr, dc = int(dr), int(dc)
        if (dr, dc) != (0, 0):
            return dr, dc
    except (TypeError, ValueError):
        pass
    return None


def show_path_animation(scheme, walked, actions) -> None:
    """Animate Pac-Man over the sequence of coordinates recorded by the agent.

    ``walked`` is expected to contain ``(row, column)`` coordinates. The
    coordinates are authoritative for the route; ``actions`` is used as a
    direction fallback and for compatibility with the Frontier API.
    Press R to replay, Escape to return to the command-line menu, or close the
    window to exit the animation.
    """
    pygame = _get_pygame()
    grid = _normalize_map(scheme)
    rows, cols = len(grid), len(grid[0])
    route = [_as_position(position) for position in walked]
    route = [position for position in route if position is not None]
    route = [
        (row, col) for row, col in route
        if 0 <= row < rows and 0 <= col < cols
    ]
    action_list = list(actions) if actions is not None else []

    if not route:
        # Keep the function useful even if an algorithm produced no path.
        show_map_animation(grid)
        return

    width, height, cell_size = _window_size(rows, cols)
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Pac-Man AI Search Simulator — Path")
    clock = pygame.time.Clock()
    assets = _load_assets(pygame, cell_size)
    step_seconds = 0.22
    replay_started_at = pygame.time.get_ticks()
    running = True
    finished = False

    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        replay_started_at = pygame.time.get_ticks()
                        finished = False

            elapsed = max(0.0, (pygame.time.get_ticks() - replay_started_at) / 1000.0)
            segment_float = elapsed / step_seconds
            segment = min(int(segment_float), len(route) - 1)
            progress = 0.0 if segment >= len(route) - 1 else segment_float - segment

            current = route[segment]
            next_position = route[min(segment + 1, len(route) - 1)]
            direction = _direction_between(current, next_position)
            if current == next_position and segment < len(action_list):
                direction = _direction_from_action(action_list[segment]) or direction

            if segment >= len(route) - 1:
                progress = 0.0
                finished = True

            margin, top = 24, 58
            start_x = margin + current[1] * cell_size + cell_size / 2
            start_y = top + current[0] * cell_size + cell_size / 2
            end_x = margin + next_position[1] * cell_size + cell_size / 2
            end_y = top + next_position[0] * cell_size + cell_size / 2
            pacman_x = int(start_x + (end_x - start_x) * progress)
            pacman_y = int(start_y + (end_y - start_y) * progress)

            screen.fill(BACKGROUND)
            subtitle = (
                f"Step {min(segment + 1, len(route))}/{len(route)}  ·  "
                + ("Completed — press R to replay" if finished else "Press Esc to return")
            )
            _draw_header(screen, pygame, "Agent path animation", subtitle)
            _draw_map(
                screen, pygame, grid, assets, cell_size,
                int(elapsed * 7) % 3, draw_map_agent=False,
            )

            # Draw the route already traversed, including the current
            # interpolated position. This also makes backtracking visible.
            centers = [
                (
                    margin + col * cell_size + cell_size // 2,
                    top + row * cell_size + cell_size // 2,
                )
                for row, col in route[: segment + 1]
            ]
            if centers:
                if len(centers) > 1:
                    pygame.draw.lines(screen, PATH, False, centers, max(3, cell_size // 9))
                pygame.draw.circle(screen, PATH, centers[0], max(3, cell_size // 8))
            if segment < len(route) - 1:
                pygame.draw.line(
                    screen, PATH, (int(start_x), int(start_y)),
                    (pacman_x, pacman_y), max(3, cell_size // 9),
                )
            _draw_pacman(
                screen, pygame, (pacman_x, pacman_y), cell_size, assets,
                int(elapsed * 7) % 3, direction,
            )

            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()
