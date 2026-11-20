from pathlib import Path
from shutil import copy2


__all__ = ["DataManager"]


class DataManager:
    """
    A class for managing data directory.
    """

    MY_DIR: Path = Path(__file__).resolve().parent
    """Path to this module."""

    DIR: Path = MY_DIR.parent
    """Path to the default data directory."""

    BINARY_DIR: Path = (DIR / "binaries")
    """Path to the binary files directory."""

    DEFAULT_DIR: Path = (DIR / "defaults")
    """Path to the directory containing the default data structure."""

    @classmethod
    def safe_get_dir(cls) -> Path:
        """
        Creates and returns a path from the DIR path.
        """

        return _safe_get(cls.DIR)

    @classmethod
    def safe_get_binary_dir(cls) -> Path:
        """
        Creates and returns a path from the BINARY_DIR path.
        """

        return _safe_get(cls.BINARY_DIR)

    @classmethod
    def safe_get_default_dir(cls) -> Path:
        """
        Creates and returns a path from the DEFAULT_DIR path.
        """

        return _safe_get(cls.DEFAULT_DIR)


    @classmethod
    def set_dir(cls, new_path: Path|str, *, create_path: bool = False) -> Path:
        """
        Sets a new value for the path DIR.
        Optionally creates a path if it does not exist.
        """

        cls.DIR = _set_dir(new_path, create_path)
        return cls.DIR

    @classmethod
    def set_binary_dir(cls, new_path: Path|str, *, create_path: bool = False) -> Path:
        """
        Sets a new value for the path BINARY_DIR.
        Optionally creates a path if it does not exist.
        """

        cls.BINARY_DIR = _set_dir(new_path, create_path)
        return cls.BINARY_DIR

    @classmethod
    def set_default_dir(cls, new_path: Path|str, *, create_path: bool = False) -> Path:
        """
        Sets a new value for the path DEFAULT_DIR.
        Optionally creates a path if it does not exist.
        """

        cls.DEFAULT_DIR = _set_dir(new_path, create_path)
        return cls.DEFAULT_DIR

    @classmethod
    def reset_dirs(cls) -> dict[str, Path|None]:
        """
        Resets all managed paths to their default values.
        Returns a dict of the custom paths, or None if the path has not been modified.
        """

        old_dir = cls.DIR
        old_binary_dir = cls.BINARY_DIR
        old_default_dir = cls.DEFAULT_DIR

        cls.DIR = cls.MY_DIR.parent
        cls.BINARY_DIR = (cls.DIR / "binaries")
        cls.DEFAULT_DIR = (cls.DIR / "defaults")

        return {"DIR": old_dir if old_dir != cls.DIR else None,
                "BINARY_DIR": old_binary_dir if old_binary_dir != cls.BINARY_DIR else None,
                "DEFAULT_DIR": old_default_dir if old_default_dir != cls.DEFAULT_DIR else None}


    @classmethod
    def init_structure(cls) -> None:
        """
        Creates the default directory structure in DIR, using the directory DEFAULT_DIR as a template.
        """

        default_dir = cls.safe_get_default_dir()
        data_dir = cls.safe_get_dir()

        if (data_dir == default_dir or data_dir in default_dir.parents or default_dir in data_dir.parents):
            raise ValueError("source and destination directories overlap")

        for item in default_dir.rglob("*"):
            relative_path = item.relative_to(default_dir)
            target = data_dir / relative_path

            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)

            elif not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                copy2(item, target)


def _safe_get(path: Path) -> Path:
    path.mkdir(parents = True, exist_ok = True)
    return path.resolve()

def _set_dir(new_path: Path|str, create_path: bool) -> Path:
    if not isinstance(new_path, (Path, str)):
        raise TypeError(f"argument 'new_path' must be a 'Path' or a 'str', got {type(new_path).__name__}")

    if type(create_path) is not bool:
        raise TypeError(f"argument 'create_path' must be a 'bool', got {type(create_path).__name__}")

    new_path = Path(new_path)

    if new_path.exists() and not new_path.is_dir():
        raise NotADirectoryError(f"'{new_path}' is not a directory")

    if create_path:
        new_path.mkdir(parents = True, exist_ok = True)

    return new_path