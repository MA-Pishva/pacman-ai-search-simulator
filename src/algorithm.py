from enum import Enum
from status import Status
from action import next_location, back_action, Action


class Algorithm(Enum):
    DFS_G = "Depth First Search Generation Test"
    DFS_E = "Depth First Search Expansion Test"
    UCS = "Uniform Cost Search"


def dfs_e(percept, frontier):
    location, status = percept

    if status == Status.BLOCK:
        return back_action(percept, frontier)

    if status == Status.FOOD:
        frontier.actions.append(Action.MOTIONLESS)
        return Action.MOTIONLESS

    next_action = frontier.next_action(location)

    if next_action is None:
        return back_action(percept, frontier)
    else:
        return next_action


def dfs_g(percept, frontier):
    location, status = percept

    if status == Status.FOOD:
        frontier.actions.append(Action.MOTIONLESS)
        return Action.MOTIONLESS

    next_action = frontier.next_action(location)

    if next_action is None:
        return back_action(percept, frontier)
    else:
        return next_action


def ucs(percept, frontier):
    location, status = percept

    if status == Status.FOOD:
        frontier.actions.append(Action.MOTIONLESS)
        return Action.MOTIONLESS

    next_actions = frontier.next_action(location)
    return next_actions
