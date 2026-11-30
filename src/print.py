from color import Color
from status import Status


def show_input(message):
    print(f"{Color.BLUE}{Color.BOLD}{message}{Color.RESET}")


def show_request(message):
    print(f"{Color.GREEN}{Color.BOLD}{message}{Color.RESET}")


def show_error(message):
    print(f"{Color.RED + Color.BOLD}{message}{Color.RESET}")


def show_solution(map_explored, scheme, frontier, agent_location):
    x, y = agent_location

    scheme[x][y] = 'a'
    map_explored[x][y] = 'a'

    show_map(scheme)
    print_solution(frontier)
    show_map(map_explored)


def print_solution(frontier):
    agent_visited = list()
    length = len(frontier)
    walked = frontier.get_walked()
    visited = frontier.get_visited()
    actions = frontier.get_actions()

    for i in range(length):
        location, status, move = walked[i], visited[walked[i]], actions[i]
        if isinstance(status, tuple):
            status = status[0]

        if status == Status.BLOCK:
            print(f'{Color.RED}{Color.BOLD}{location} ---- {status} ---- {move}{Color.RESET}')
        elif status == Status.FOOD:
            print(f'{Color.PINK}{Color.BOLD}{location} ---- {status} ---- {move}{Color.RESET}')
        elif is_back_move(location, agent_visited):
            print(f'{Color.YELLOW}{Color.BOLD}{location} ---- {status} ---- {move}{Color.RESET}')
        else:
            print(f'{Color.GREEN}{Color.BOLD}{location} ---- {status} ---- {move}{Color.RESET}')

        agent_visited.append(location)


def is_back_move(location, agent_visited):
    return location in agent_visited


def show_map(map_data):
    for row in map_data:
        for cell in row:
            if cell == Status.BLOCK.value:
                print(Color.BLUE + Color.BOLD + " " + cell, end=Color.RESET)
            elif cell == Status.FOOD.value:
                print(Color.RED + Color.BOLD + cell, end=Color.RESET)
            elif cell == Status.EMPTY.value:
                print(Color.GREEN + Color.BOLD + " " + cell, end=Color.RESET)
            elif cell == 'a':
                print(Color.YELLOW + Color.BOLD + " " + cell, end=Color.RESET)
            else:
                print(Color.PINK + Color.BOLD + " " + cell, end=Color.RESET)
        print()
