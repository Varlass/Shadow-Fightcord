from pathlib import Path
from typing import Any, TypedDict, NamedTuple
from collections import namedtuple
from .vendor.yaml import safe_load


__all__ = ["IdsList",
           "DEFAULT_WHITELIST", "DEFAULT_BLACKLIST"]


class NamedMembers(TypedDict):
    Developer: str|int

class NamedRoles(TypedDict):
    ...

class NamedChannels(TypedDict):
    ...

class NamedGuilds(TypedDict):
    ...

YAML_FILE = "IdsList.yaml"
ENTITY_KEYS = ("Members", "Roles", "Channels", "Guilds")
SECTIONS = ("Whitelist", "Blacklist")


def load_yaml() -> Any:
    yaml_path = Path(__file__).resolve().parent / YAML_FILE

    if not yaml_path.exists():
        raise FileNotFoundError("missing IdsList.yaml")

    with open(yaml_path, mode = "r", encoding = "utf-8") as file:
        return safe_load(file)

def validate_yaml_structure(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise TypeError(f"{YAML_FILE}: expected 'dict'")

    check_keys(data, (*ENTITY_KEYS, *SECTIONS), YAML_FILE)

    for key in ENTITY_KEYS:
        value = data[key]

        if value is None:
            data[key] = {}
            continue

        if not isinstance(value, dict):
            raise TypeError(f"{key}: expected 'dict' or 'None'")

        for name, entity_id in value.items():
            if not isinstance(name, str):
                raise TypeError(f"{key}: names must be 'str'")

            if not isinstance(entity_id, (str, int)) or isinstance(entity_id, bool):
                raise TypeError(f"{key}.{name}: expected 'str' or 'int'")

    for section in SECTIONS:
        value = data[section]

        if not isinstance(value, dict):
            raise TypeError(f"{section}: expected 'dict'")

        check_keys(value, ENTITY_KEYS, section)

        for key in ENTITY_KEYS:
            items = value[key]

            if items is None:
                value[key] = []
                continue

            if not isinstance(items, list):
                raise TypeError(f"{section}.{key}: expected 'list' or 'None'")

            items[:] = [item for item in items if item is not None]
            for index, name in enumerate(items):
                if not isinstance(name, str):
                    raise TypeError(f"{section}.{key}[{index}]: expected 'str'")

                if name not in data[key]:
                    raise ValueError(f"{section}.{key}[{index}]: unknown reference {name!r} in {key}")

    return data

def check_keys(obj: dict, expected: tuple[str, ...], path: str):
    missing = set(expected) - obj.keys()
    unknown = obj.keys() - set(expected)

    if missing:
        raise KeyError(f"{path}: missing keys: {sorted(missing)}")

    if unknown:
        raise KeyError(f"{path}: unknown keys: {sorted(unknown)}")


def create_ids_namedtuple(name: str, data: dict[str, str|int]) -> NamedTuple:
    cls = namedtuple(name, data.keys())
    return cls(**data)


ids_list = load_yaml()
ids_list = validate_yaml_structure(ids_list)

DEFAULT_WHITELIST = frozenset(ids_list[category][name]
                              for category, names in ids_list["Whitelist"].items()
                              for name in names)
DEFAULT_BLACKLIST = frozenset(ids_list[category][name]
                              for category, names in ids_list["Whitelist"].items()
                              for name in names)

class IdsList:
    members: NamedMembers = create_ids_namedtuple("Members", ids_list["Members"])
    roles: NamedRoles = create_ids_namedtuple("Roles", ids_list["Roles"])
    channels: NamedChannels = create_ids_namedtuple("Channels", ids_list["Channels"])
    guilds: NamedGuilds = create_ids_namedtuple("Guilds", ids_list["Guilds"])