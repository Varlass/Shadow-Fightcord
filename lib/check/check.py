from discord.ext.commands import check
from collections import namedtuple
from typing import NamedTuple, Protocol

from data.manager import FileManager
from lib.unifer import unifer, UniferContext


__all__ = ["white_list", "black_list", "IdsList"]


class NamedMembers(Protocol):
    Developer: int|None

class NamedRoles(Protocol):
    ...

class NamedChannels(Protocol):
    ...

class NamedGuilds(Protocol):
    ...


check_list = FileManager("id_list.yaml").read()


def create_ids_namedtuple(name: str, data: dict) -> NamedTuple:
    cls = namedtuple(name, data.keys())
    return cls(*data.values())

class IdsList:
    members: NamedMembers = create_ids_namedtuple("Members", check_list["Members"])
    roles: NamedRoles = create_ids_namedtuple("Roles", check_list["Roles"])
    channels: NamedChannels = create_ids_namedtuple("Channels", check_list["Channels"])
    guilds: NamedGuilds = create_ids_namedtuple("Guilds", check_list["Guilds"])

whitelist: frozenset[int] = frozenset(id for category, key in check_list["White_List"].items() for id in check_list[category][key])
blacklist: frozenset[int] = frozenset(id for category, key in check_list["Black_List"].items() for id in check_list[category][key])


def _checker(ids_set: set[int]|list[int]|tuple[int, ...]|int, second_set: set[int]|None, invert: bool):
    if isinstance(ids_set, int):
        ids_set = {ids_set}

    elif isinstance(ids_set, (list, tuple)):
        ids_set = {*ids_set}

    elif not isinstance(ids_set, set):
        raise TypeError(f"ids_set must be a 'set[int]', 'list[int]', 'tuple[int]' or 'int', got {type(ids_set).__name__}")

    if not all(isinstance(item, int) for item in ids_set):
        raise TypeError(f" all id must be a 'int'")

    ids_set = ids_set|second_set if second_set else ids_set

    @unifer
    async def predicate(context: UniferContext) -> bool:
        guild_ids = ({*{role.id for role in context.author.roles},
                     context.guild.id,
                     context.guild.owner_id}
                     if context.guild else set())

        ids = {context.author.id,
               context.channel.id,
               *guild_ids} - None

        return any(id in ids_set for id in ids) != invert

    return check(predicate)


def white_list(white_set: set[int]|list[int]|tuple[int, ...]|int, bypass: bool = True):
    """
    A decorator for cheking a user ID against a whitelist of IDs.
    """

    if not isinstance(bypass, bool):
        raise TypeError(f"'bypass' must be a 'bool', got {type(bypass).__name__}")

    second_set = whitelist if bypass else None

    return _checker(white_set, second_set, invert = False)

def black_list(black_set: set[int]|list[int]|tuple[int, ...]|int, bypass: bool = True):
    """
    A decorator for cheking a user ID against a blacklist of IDs.
    """

    if not isinstance(bypass, bool):
        raise TypeError(f"'bypass' must be a 'bool', got {type(bypass).__name__}")

    second_set = blacklist if bypass else None

    return _checker(black_set, second_set, invert = True)