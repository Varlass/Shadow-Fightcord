from pathlib import Path
from platform import system, machine
from sys import path as p

from .data_manager import DataManager


__all__ = ["BinaryManager"]


class BinaryManager:
    """
    A class for managming compilation and compilated file.
    """

    DEFAULT_BUILD_FILES: dict[str, str] = {}

    def __init__(self, binary_dir: Path|str = DataManager.DIR / "binaries"):
        if not isinstance(binary_dir, (Path, str)):
            raise TypeError(f"'binary_dir' must be a 'pathlib.Path' or a 'str', got {type(binary_dir).__name__}")

        self.system: str = system().lower()
        self.machine: str = machine().lower()
        self.binary_dir = self._create_binary_dir(binary_dir)


    def register(self) -> bool:
        binary_path: Path = self.binary_dir / self.system / self.machine

        if not binary_path.is_dir():
            return False

        path = str(binary_path.resolve())

        if path not in p:
            p.insert(0, path)

        return True

    def build(self, build_files: dict[str, str] = DEFAULT_BUILD_FILES) -> bool:
        if not isinstance(build_files, dict):
            raise TypeError(f"'build_files' must be a 'dict', got {type(build_files).__name__}")
        # Реализовать коппиляцию вводных файлов под текущую систему, используя карту компиляторов под формат файла.


    @staticmethod
    def _create_binary_dir(binary_dir: Path|str) -> Path:
        binary_dir = Path(binary_dir)

        if not binary_dir.is_absolute():
            binary_dir: Path = DataManager.DIR / binary_dir

        return binary_dir