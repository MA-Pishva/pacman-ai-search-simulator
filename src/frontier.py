from algorithm import Algorithm
from action import Action, next_location
from status import get_status, Status


class Frontier:
    def __init__(self, visited, walked, algorithm, scheme, map_explored, costs=None, agent_location=None):
        self.frontier = list()
        self.actions = list()
        self.next = [Action.RIGHT, Action.DOWN, Action.LEFT, Action.UP]
        self.visited = visited
        self.walked = walked
        self.algorithm = algorithm
        self.scheme = scheme
        self.costs = costs
        self.map_explored = map_explored

        if algorithm == Algorithm.UCS:
            self.visited.update({agent_location: (Status.EMPTY, 0)})

    def __len__(self):
        return len(self.walked)

    def next_action(self, current_location):
        if self.algorithm == Algorithm.DFS_E:
            return self.__next_dfs_e(current_location)
        elif self.algorithm == Algorithm.DFS_G:
            return self.__next_dfs_g(current_location)
        else:
            return self.__next_ucs(current_location)

    def get_walked(self):
        return self.walked

    def get_visited(self):
        return self.visited

    def get_actions(self):
        return self.actions

    def get_algorithm(self):
        return self.algorithm

    def get_previous_action(self, location):
        index = self.walked.index(location) - 1
        location = self.walked[index]
        status = get_status(location, self.scheme)

        self.walked.append(location)
        self.visited.update({location: status})

        previous_action = self.__reversed_action(self.actions[index])
        self.actions.append(previous_action)

        return previous_action

    def __next_dfs_e(self, current_location):
        for i in range(4):
            next_action = self.next[i]
            next_loc = next_location(current_location, next_action)
            next_status = get_status(next_loc, self.scheme)

            if next_loc not in self.walked and self.visited.get(next_loc) is None:
                self.walked.append(next_loc)
                self.visited.update({next_loc: next_status})
                self.actions.append(next_action)
                return next_action
        return None

    def __next_dfs_g(self, current_location):
        action, loc = None, None

        for i in range(4):
            next_action = self.next[3 - i]
            next_loc = next_location(current_location, next_action)
            next_status = get_status(next_loc, self.scheme)
            self.visited.update({next_loc: next_status})
            x, y = next_loc
            self.map_explored[x][y] = next_status.value

            if next_status == Status.FOOD:
                self.walked.append(next_loc)
                self.actions.append(next_action)
                return next_action

            if next_loc not in self.walked and self.visited.get(next_loc) != Status.BLOCK:
                action, loc = next_action, next_loc

        if action is not None:
            self.walked.append(loc)
            self.actions.append(action)

        return action

    def __next_ucs(self, current_location):
        status, p_cost = self.visited.get(current_location)

        for i in range(4):
            new_action, new_cost = self.next[i], self.costs[i]
            new_loc = next_location(current_location, new_action)
            new_status = get_status(new_loc, self.scheme)
            x, y = new_loc
            self.map_explored[x][y] = new_status.value
            if self.visited.get(new_loc) is not None or new_status == Status.BLOCK:
                continue

            self.__add({new_loc: new_cost + p_cost})
            self.visited.update({new_loc: (new_status, p_cost + new_cost)})

        item = self.__pop()
        location, cost = list(item.keys())[0], list(item.values())[0]

        next_actions = self.__new_actions(current_location, location)
        return next_actions

    def __new_actions(self, current_location, location):
        new_actions = list()

        for i in range(4):
            next_action = self.next[i]
            next_loc = next_location(current_location, next_action)

            if next_loc == location:
                self.walked.append(next_loc)
                self.actions.append(next_action)
                new_actions.append(next_action)
                return new_actions

        new_actions = self.__back_actions(current_location, location)
        return new_actions

    def __add(self, item):
        if item in self.frontier:
            return

        new_cost, index = list(item.values())[0], 0
        for i in range(len(self.frontier)):
            cost_item = list(self.frontier[i].values())[0]
            if new_cost < cost_item:
                index = i
                break
        else:
            index = len(self.frontier)

        self.frontier.insert(index, item)

    def __pop(self):
        return self.frontier.pop(0)

    @staticmethod
    def __reversed_action(action):
        if action == Action.RIGHT:
            return Action.LEFT
        elif action == Action.LEFT:
            return Action.RIGHT
        elif action == Action.UP:
            return Action.DOWN
        else:
            return Action.UP

    def __back_actions(self, current_location, target_location):
        neighbors, neighbor, actions, locations = list(), None, list(), list()
        neighbors.append(next_location(target_location, Action.RIGHT))
        neighbors.append(next_location(target_location, Action.LEFT))
        neighbors.append(next_location(target_location, Action.DOWN))
        neighbors.append(next_location(target_location, Action.UP))

        for i in range(4):
            if neighbors[i] in self.walked and get_status(neighbors[i], self.scheme) != Status.BLOCK:
                neighbor = neighbors[i]

        actions, locations = self.__find_path(2, 1, neighbor, actions, locations, current_location)

        self.actions += actions
        self.walked += locations

        for i in range(4):
            action = self.next[i]
            next_loc = next_location(neighbor, action)
            if next_loc == target_location:
                actions.append(action)
                self.actions.append(action)
                self.walked.append(next_loc)
                break

        return actions

    def __find_path(self, i, index, neighbor, actions, locations, current_location):
        while True:
            if self.walked[-i] == neighbor:
                actions.append(self.__reversed_action(self.actions[-index]))
                locations.append(self.walked[-i])
                return actions, locations

            elif self.walked[-i] != current_location:
                if self.walked[-i] in locations:
                    loc, a = locations.pop(), actions.pop()
                    while loc != self.walked[-i]:
                        loc = locations.pop()
                        a = actions.pop()

                    locations.append(loc), actions.append(a)
                else:
                    actions.append(self.__reversed_action(self.actions[-index]))
                    locations.append(self.walked[-i])
                    current_location = self.walked[-i]

            i += 1
            index += 1
