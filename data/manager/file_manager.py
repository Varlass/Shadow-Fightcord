from json import load as json_load, dump as json_dump
from .vendor.yaml import safe_load, safe_dump
from tomllib import load as toml_load
from .vendor.tomli_w import dump as toml_dump
from .vendor.msgpack import unpackb, pack

from pathlib import Path
from tempfile import NamedTemporaryFile
from shutil import copy2
from typing import Protocol, Any, TextIO, IO, ClassVar

from .data_manager import DataManager


__all__ = ["FileManager"]


class Format(Protocol):
    binary_io: ClassVar[bool]

    @staticmethod
    def read(file: IO[Any]) -> Any:
        ...

    @staticmethod
    def write(file: IO[Any], data: Any) -> None:
        ...


class TxtFormat:
    binary_io = False

    @staticmethod
    def read(file: TextIO) -> str:
        return file.read()

    @staticmethod
    def write(file: TextIO, data: Any) -> None:
        file.write(str(data))

class JsonFormat:
    binary_io = False

    @staticmethod
    def read(file: TextIO) -> Any:
        return json_load(file)

    @staticmethod
    def write(file: TextIO, data: Any) -> None:
        json_dump(data, file, ensure_ascii = False, indent = 4)

class YamlFormat:
    binary_io = False

    @staticmethod
    def read(file: TextIO) -> Any:
        return safe_load(file)

    @staticmethod
    def write(file: TextIO, data: Any) -> None:
        safe_dump(data, file, allow_unicode = True, sort_keys = False)

class TomlFormat:
    binary_io = True

    @staticmethod
    def read(file: IO[Any]) -> Any:
        return toml_load(file)

    @staticmethod
    def write(file: IO[Any], data: Any) -> None:
        toml_dump(data, file)

class MsgpackFormat:
    binary_io = True

    @staticmethod
    def read(file: IO[Any]) -> Any:
        data = file.read()

        if not data:
            return {}

        return unpackb(file, raw = False)

    @staticmethod
    def write(file: IO[Any], data: Any) -> None:
        pack(data, file, use_bin_type = True)


class FileManager:
    """
    A class for unified handling of text and structured data formats, regardless of their storage representation (textual or binary).

    Supported formats:
    - TEXT (.txt, .text, .log)
    - JSON (.json)
    - YAML (.yaml, .yml)
    - TOML (.toml)
    - MSGPACK (.msgpack, .mpk)

    If the file extension does not match the intended format, specify the format using the 'file_format' argument.
    """

    def __init__(self, file_path: Path|str, *, file_format: str|None = None, create_file: bool = False):
        self.file, self.format = _get_path_and_format(file_path, file_format, create_file)
        self._mode_kwargs: dict[str, dict[str, str]] = ({"read": {"mode": "r", "encoding": "utf-8"},
                                                         "write": {"mode": "w", "encoding": "utf-8"}}
                                                        if not self.format.binary_io else
                                                        {"read": {"mode": "rb"},
                                                         "write": {"mode": "wb"}})


    def read(self) -> Any:
        """
        Reads and returns the contents of the File.
        """

        with open(self.file, **self._mode_kwargs["read"]) as file:
            return self.format.read(file)

    def write(self, data: Any) -> None:
        """
        Writes 'data' to the File safely with backup.
        """

        backup_path = None

        if self.file.exists():
            try:
                with NamedTemporaryFile(dir = self.file.parent, delete = False,
                                        prefix = f".{self.file.name}.", suffix = ".backup") as backup_file:
                    backup_path = Path(backup_file.name)

                copy2(self.file, backup_path)

            except Exception:
                if backup_path and backup_path.exists():
                    backup_path.unlink()

                raise

        try:
            
            with open(self.file, **self._mode_kwargs["write"]) as file:
                self.format.write(file, data)

        except Exception:
            if backup_path and backup_path.exists():
                backup_path.replace(self.file)

            else:
                self.file.unlink(missing_ok = True)
                
            raise

        if backup_path and backup_path.exists():
            backup_path.unlink()

    def update(self, data: Any) -> None:
        """
        Updates the file by merging its existing contents with new data safely with backup.

        The merging behavior depends on the types of the existing and new data.
        Unsupported combinations raise TypeError.
        """

        if self.file.exists() or self.file.stat().st_size == 0:
            data = _merge(self.read(), data)

        self.write(data)


def _get_path_and_format(file_path: Path|str, file_format: str|None, create_file: bool) -> tuple[Path, type[Format]]:
    if isinstance(file_path, str):
        file_path = DataManager.DIR / file_path

    elif not isinstance(file_path, Path):
        raise TypeError(f"argument 'file_path' must be a Path or str, got {type(file_path).__name__}")

    if type(create_file) is not bool:
        raise TypeError(f"argument 'create_file' must be a 'bool', got {type(create_file).__name__}")

    file_suffix: str = file_path.suffix
    file_format = _get_format(file_format if file_format is not None else file_suffix)

    if file_path.exists() and not file_path.is_file():
        raise IsADirectoryError("path must be a file")

    if create_file:
        file_path.parent.mkdir(parents = True, exist_ok = True)
        file_path.touch(exist_ok = True)

    elif not file_path.exists():
        raise FileNotFoundError(f"file does not exist: {file_path}")

    return file_path, file_format

def _get_format(file_format: str) -> type[Format]:
    if not isinstance(file_format, str):
        raise TypeError(f"argument 'file_format' must be a 'str', got {type(file_format).__name__}")

    file_format = file_format.removeprefix(".").lower()

    if file_format in FORMATS:
        return FORMATS[file_format]

    raise ValueError(f"unsupported file format: {file_format}")


NAMED_COLLECTION = dict
UNNAMED_COLLECTION : tuple[type, ...]= (list, tuple, set, frozenset)
PRIMITIVE: tuple[type, ...] = (str, int, float, bool, type(None))

def _merge(old_data: Any, new_data: Any) -> Any:
    if isinstance(old_data, NAMED_COLLECTION) and isinstance(new_data, NAMED_COLLECTION):
        return old_data|new_data

    if isinstance(old_data, UNNAMED_COLLECTION) and isinstance(new_data, PRIMITIVE):
        return type(old_data)([*old_data, new_data])

    if isinstance(old_data, PRIMITIVE) and isinstance(new_data, UNNAMED_COLLECTION):
        return type(new_data)([old_data, *new_data])

    if isinstance(old_data, UNNAMED_COLLECTION) and isinstance(new_data, UNNAMED_COLLECTION):
        return type(old_data)([*old_data, *new_data])

    if isinstance(old_data, PRIMITIVE) and isinstance(new_data, PRIMITIVE):
        return [old_data, new_data]

    raise TypeError(f"Cannot merge {type(old_data).__name__} with {type(new_data).__name__}")


FORMATS: dict[str, type[Format]] = {
    "txt": TxtFormat,
    "text": TxtFormat,
    "log": TxtFormat,

    "json": JsonFormat,

    "yaml": YamlFormat,
    "yml": YamlFormat,

    "toml": TomlFormat,
    
    "msgpack": MsgpackFormat,
    "mpk": MsgpackFormat
    }