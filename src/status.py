from enum import Enum


class Status(Enum):
    EMPTY = '-'
    FOOD = "f"
    BLOCK = "*"


def get_status(location, scheme):
    x, y = location
    status = scheme[x][y]

    if status == Status.EMPTY.value:
        return Status.EMPTY
    elif status == Status.BLOCK.value:
        return Status.BLOCK
    else:
        return Status.FOOD
