import random


class Cell:
    wall_pairs = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'N': True, 'S': True, 'E': True, 'W': True}

    def has_all_walls(self):
        return all(self.walls.values())

    def knock_down_wall(self, other, wall):
        self.walls[wall] = False
        other.walls[Cell.wall_pairs[wall]] = False


class Maze:
    def __init__(self, nx, ny, ix=0, iy=0):
        self.nx, self.ny = (nx - 1) // 2, (ny - 1) // 2
        self.ix, self.iy = ix, iy
        self.maze_map = [[Cell(x, y) for y in range(ny)] for x in range(nx)]

    def cell_at(self, x, y):
        return self.maze_map[x][y]

    def get_maze(self):
        maze_rows = [['*'] * ((self.nx * 2) + 1)]

        for y in range(self.ny):
            maze_row = ['*']
            for x in range(self.nx):
                if self.maze_map[x][y].walls['E']:
                    maze_row.append('-')
                    maze_row.append('*')
                else:
                    maze_row.append('-')
                    maze_row.append('-')
            maze_rows.append(maze_row)

            maze_row = ['*']
            for x in range(self.nx):
                if self.maze_map[x][y].walls['S']:
                    maze_row.append('*')
                    maze_row.append('*')
                else:
                    maze_row.append('-')
                    maze_row.append('*')
            maze_rows.append(maze_row)

        return maze_rows

    def find_valid_neighbours(self, cell):
        delta = [('W', (-1, 0)),
                 ('E', (1, 0)),
                 ('S', (0, 1)),
                 ('N', (0, -1))]
        neighbours = []
        for direction, (dx, dy) in delta:
            x2, y2 = cell.x + dx, cell.y + dy
            if (0 <= x2 < self.nx) and (0 <= y2 < self.ny):
                neighbour = self.cell_at(x2, y2)
                if neighbour.has_all_walls():
                    neighbours.append((direction, neighbour))
        return neighbours

    def make_maze(self):
        n = self.nx * self.ny
        cell_stack = []
        current_cell = self.cell_at(self.ix, self.iy)
        nv = 1

        while nv < n:
            neighbours = self.find_valid_neighbours(current_cell)

            if not neighbours:
                current_cell = cell_stack.pop()
                continue

            direction, next_cell = random.choice(neighbours)
            current_cell.knock_down_wall(next_cell, direction)
            cell_stack.append(current_cell)
            current_cell = next_cell
            nv += 1

    @staticmethod
    def repair_maze(x, y, maze):
        if x % 2 == 0:
            if x >= 6:
                maze[-1] = ['*'] + ['-'] + ['*'] * (y - 4) + ['-'] + ['*']
                maze.append(['*'] * y)
            else:
                maze[-1] = ['*'] + ['-'] * (y - 2) + ['*']
                maze.append(['*'] * (y - 1))

        if y % 2 == 0:
            for i in range(x):
                if len(maze[i]) != y:
                    if i == 0 or i == len(maze) - 1:
                        maze[i].append("*")
                    elif 2 <= i < x - 3:
                        maze[i][-1] = '*'
                        maze[i].append('*')
                    else:
                        maze[i][-1] = '-'
                        maze[i].append('*')

        return maze
