from action import Action, next_location
from algorithm import Algorithm, dfs_e, dfs_g, ucs
from animation import show_map_animation, show_path_animation
from frontier import Frontier
from map import owned_map, random_map
from print import show_error, show_input, show_request, show_solution
from status import get_status

PERCEPT = list()
frontier = Frontier(None, None, None, None, None)
scheme = list()


def environments(action):
    new_location = next_location(PERCEPT[0], action)
    return [new_location, get_status(new_location, scheme)]


def agent(percept):
    global frontier

    if frontier.get_algorithm() == Algorithm.UCS:
        return ucs(percept, frontier)
    elif frontier.get_algorithm() == Algorithm.DFS_E:
        return dfs_e(percept, frontier)
    else:
        return dfs_g(percept, frontier)


def main():
    global PERCEPT, frontier, scheme
    visited, walked, scheme, costs, algorithm = dict(), list(), list(), list(), None

    while True:
        show_input("1- Read input from file")
        show_input("2- Create a random example")
        show_request("Please enter one option: ")

        choice = input().strip(" ")

        match choice:
            case "1":
                file_name = "inputs.txt"
                m, n, costs, scheme, map_explored, visited, PERCEPT, agent_location = owned_map(file_name)
                break
            case "2":
                m, n, scheme, map_explored, visited, PERCEPT, agent_location = random_map()
                costs = []
                show_request("Please enter the cost of right movement: ")
                costs.append(int(input().strip()))
                show_request("Please enter the cost of down movement: ")
                costs.append(int(input().strip()))
                show_request("Please enter the cost of left movement: ")
                costs.append(int(input().strip()))
                show_request("Please enter the cost of up movement: ")
                costs.append(int(input().strip()))
                break
            case _:
                show_error("Please choose a valid option!")

    while True:
        show_input("1- Use DFS generation test Algorithm")
        show_input("2- Use DFS expansion test Algorithm")
        show_input("3- Use UCS Algorithm")
        show_request("Please choose an option: ")

        algorithm = input().strip(" ")

        match algorithm:
            case "1":
                algorithm = Algorithm.DFS_G
                break
            case "2":
                algorithm = Algorithm.DFS_E
                break
            case "3":
                algorithm = Algorithm.UCS
                break
            case _:
                show_error("Please choose a valid option!")

    walked.append(PERCEPT[0])
    visited.update({PERCEPT[0]: PERCEPT[1]})

    if algorithm != Algorithm.UCS:
        frontier = Frontier(visited, walked, algorithm, scheme, map_explored)
    else:
        frontier = Frontier(visited, walked, algorithm, scheme, map_explored, costs, agent_location)

    while True:
        action = agent(PERCEPT)

        if action == Action.MOTIONLESS:
            break

        PERCEPT = environments(action)
        x, y = PERCEPT[0]
        frontier.map_explored[x][y] = PERCEPT[1].value

    show_solution(frontier.map_explored, scheme, frontier, agent_location)

    while True:
        show_input("1- Show animation map")
        show_input("2- Show animation map explored")
        show_input("3- Show animation path")
        show_input("4- Exit")
        show_request("Please choose an option: ")

        choice = input().strip(" ")

        match choice:
            case "1":
                show_map_animation(scheme)
            case "2":
                show_map_animation(map_explored)
            case "3":
                show_path_animation(scheme, frontier.get_walked(), frontier.get_actions())
            case "4":
                break
            case _:
                show_error("Please choose a valid option!")


if __name__ == '__main__':
    main()
