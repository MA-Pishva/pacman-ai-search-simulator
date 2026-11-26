from enum import Enum


class Action(Enum):
    RIGHT = (0, 1)
    LEFT = (0, -1)
    UP = (-1, 0)
    DOWN = (1, 0)
    MOTIONLESS = (0, 0)


def back_action(percept, frontier):
    previous_action = frontier.get_previous_action(percept[0])
    return previous_action


def next_location(current_location, action):
    if isinstance(action, list):
        for a in action:
            current_location = tuple(map(sum, zip(current_location, a.value)))
        return current_location
    return tuple(map(sum, zip(current_location, action.value)))
