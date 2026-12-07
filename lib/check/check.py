from discord.ext.commands import check, CheckFailure
from typing import Iterable

from lib.unifer import unifer, UniferContext

from .IdsList_import import IdsList, DEFAULT_WHITELIST, DEFAULT_BLACKLIST


__all__ = ["white_list", "black_list","IdsList",
           "IdsListCheckFailure"]


class IdsListCheckFailure(CheckFailure):
    ...


def _checker(ids_set: Iterable[int]|int, second_set: set[int]|set, invert: bool):
    if isinstance(ids_set, int):
        ids_set = {ids_set}

    elif isinstance(ids_set, Iterable):
        ids_set = set(ids_set)

    else:
        raise TypeError(f"ids_set must be a 'Iterable[int]' or 'int', got {type(ids_set).__name__}")

    if not all(isinstance(item, int) and not isinstance(item, bool) for item in ids_set):
        raise TypeError(f" all id must be a 'int'")

    ids_set = ids_set|second_set

    @unifer
    async def predicate(context: UniferContext) -> bool:
        guild_ids = ({*{role.id for role in context.author.roles},
                     context.guild.id,
                     context.guild.owner_id}
                     if context.guild else set())

        ids = {id for id in (context.author.id,
                             context.channel.id,
                             *guild_ids)
               if isinstance(id, (str, int)) and not isinstance(id, bool)}

        if ids.isdisjoint(ids_set) == invert:
            return True

        raise IdsListCheckFailure()

    return check(predicate)


def white_list(white_set: Iterable[int]|int = (), /, default_white_list: bool = True):
    """
    A decorator for cheking a user ID against a whitelist of IDs.
    """

    if not isinstance(default_white_list, bool):
        raise TypeError(f"'default_white_list' must be a 'bool', got {type(default_white_list).__name__}")

    second_set = DEFAULT_WHITELIST if default_white_list else set()

    return _checker(white_set, second_set, invert = False)

def black_list(black_set: Iterable[int]|int = (), /, default_black_list: bool = True):
    """
    A decorator for cheking a user ID against a blacklist of IDs.
    """

    if not isinstance(default_black_list, bool):
        raise TypeError(f"'default_black_list' must be a 'bool', got {type(default_black_list).__name__}")

    second_set = DEFAULT_BLACKLIST if default_black_list else set()

    return _checker(black_set, second_set, invert = True)