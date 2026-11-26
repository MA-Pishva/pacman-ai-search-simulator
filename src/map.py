import os
from maze import Maze
from status import Status
from print import show_input, show_error
from random import randint


def owned_map(file_name):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, file_name)
    visited, scheme = dict(), list()

    with open(full_path, 'r', encoding='utf-8') as file:
        m, n = map(int, file.readline().split(","))
        agent_location = tuple(map(int, file.readline().split(",")))
        costs = list(map(int, file.readline().split(",")))
        map_explored, visited = build_map(m, n, "?", visited)

        x, y = agent_location
        map_explored[x][y] = Status.EMPTY.value

        for _ in range(m):
            line = file.readline()
            scheme.append(list(line.rstrip("\n")))

    scheme[x][y] = Status.EMPTY.value
    percept = [agent_location, Status.EMPTY]

    return m, n, costs, scheme, map_explored, visited, percept, agent_location


def random_map():
    visited = dict()

    while True:
        try:
            show_input("Enter the number of rows: ")
            m = int(input())

            show_input("Enter the number of cols: ")
            n = int(input())
            break
        except Exception:
            show_error("Please enter a valid number!")
            continue

    maze = Maze(n, m, 0, 0)
    maze.make_maze()
    scheme = maze.get_maze()
    scheme = maze.repair_maze(m, n, scheme)

    x, y = random_location(m, n, scheme)
    scheme[x][y] = Status.FOOD.value

    agent_location = random_location(m, n, scheme)
    x, y = agent_location
    scheme[x][y] = Status.EMPTY.value

    map_explored, visited = build_map(m, n, "?", visited)
    map_explored[x][y] = Status.EMPTY.value
    percept = [(x, y), Status.EMPTY]

    return m, n, scheme, map_explored, visited, percept, agent_location


def random_location(m, n, scheme):
    x, y = randint(1, m - 2), randint(1, n - 2)
    while scheme[x][y] != Status.EMPTY.value:
        x, y = randint(1, m - 2), randint(1, n - 2)
    return x, y


def build_map(m, n, character, visited):
    map_explored = list()

    for i in range(m):
        if i == 0 or i == m - 1:
            map_explored.append(['*' for _ in range(n)])
            for j in range(n):
                visited.update({(i, j): Status.BLOCK})
        else:
            map_explored.append(['*'] + [character for _ in range(n - 2)] + ['*'])
            visited.update({(i, 0): Status.BLOCK})
            visited.update({(i, n - 1): Status.BLOCK})

    return map_explored, visited
