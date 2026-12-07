from __future__ import annotations
from sqlite3 import connect, Connection, Row, Cursor
from pathlib import Path
from dataclasses import dataclass, field
from threading import Lock
from collections.abc import Iterable, Sequence, Mapping
from typing import Any, TypeAlias

from .data_manager import DataManager


__all__ = ["SQLiteManager", "connections"]


class SQLiteManager:
    """
    A wrapper class for the SQLite3 library.
    """

    def __init__(self, file: Path|str, *, timeout: float = 5.0, row_factory: bool = True):
        (file_name, connection) = _connect(file, timeout, row_factory)

        self.file_name: str = file_name
        self._connection: Connection|None = connection

        connections.add(self)

    def __enter__(self) -> "SQLiteManager":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        try:
            if exc_type is None:
                self.commit()

            else:
                self.rollback()

        finally:
            self.close()


    def commit(self) -> None:
        self.connection.commit()

    def rollback(self) -> None:
        self.connection.rollback()

    def execute(self, sql: str, parameters: _Parameters = (), /) -> Cursor:
        return self.connection.execute(sql, parameters)

    def executemany(self, sql: str, parameters: Iterable[_Parameters], /) -> Cursor:
        return self.connection.executemany(sql, parameters)

    def executescript(self, sql_script: str, /) -> Cursor:
        return self.connection.executescript(sql_script)


    def table_create(self, table_name: str|None = None, *, if_not_exists: bool = True, **schemes: type) -> Cursor:
        """
        Create SQLite table.
        """

        if not schemes:
            raise ValueError("At least one column is required.")

        if not isinstance(table_name, (str, type(None))):
            raise TypeError(f"argument 'table_name' must be a 'str' or 'None', got {type(table_name).__name__}")

        if type(if_not_exists) is not bool:
            raise TypeError(f"argument 'if_not_exists' must be a 'bool', got {type(if_not_exists).__name__}")

        if not all(isinstance(scheme, type) for scheme in schemes.values()):
            raise TypeError(f"all values in 'schemes' must be types, got: " +
                            ', '.join(f'{key} = {value!r}' for key, value in schemes.items()))

        table_name: str = _quote_identifier(table_name if table_name is not None else self.file_name)

        columns = []
        for column_name, py_type in schemes.items():
            if py_type not in TYPE_MAP:
                raise TypeError(f"Unsupported Python type: {py_type.__name__}.")

            sql_type = TYPE_MAP[py_type]
            columns.append(f"{_quote_identifier(column_name)} {sql_type}")

        query = f"CREATE TABLE{' IF NOT EXISTS' if if_not_exists else ''} {table_name} ({', '.join(columns)})"

        return self.connection.execute(query)


    @property
    def connection(self) -> Connection:
        if self._connection is None:
            raise RuntimeError("connection is closed")

        return self._connection

    def close(self) -> None:
        """
        Closes the connection to the file.
        """

        if self._connection is None:
            return

        self.connection.close()
        self._connection = None
        connections.delete(self)


def _connect(file: Path|str, timeout: float, row_factory: bool) -> tuple[str, Connection]:

    if not isinstance(file, (Path, str)):
        raise TypeError(f"argument 'file' must be a 'pathlib.Path' or 'str', got {type(file).__name__}")

    if type(timeout) is bool:
        raise TypeError(f"argument 'timeout' must be a 'float', got {type(timeout).__name__}")

    if type(row_factory) is not bool:
        raise TypeError(f"argument 'row_factory' must be a 'bool', got {type(row_factory).__name__}")

    if isinstance(file, str):
        file = DataManager.DIR / file

    if file.exists() and not file.is_file():
        raise ValueError("database path must be a file")

    file_name: str = file.stem
    file_path: Path = file

    if not file_name:
        file_name: str = "sql_file"

    connection = connect(file_path, timeout = timeout, check_same_thread = False)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        if row_factory:
            connection.row_factory = Row

    except Exception:
        connection.close()
        raise

    return (file_name, connection)

def _quote_identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


_Parameters: TypeAlias = Sequence[Any]|Mapping[str, Any]

TYPE_MAP: dict[type, str] = {str: "TEXT",
                             int: "INTEGER",
                             float: "REAL",
                             bool: "INTEGER",
                             bytes: "BLOB"}


@dataclass(slots = True, eq = False)
class Connections:
    managers: set[SQLiteManager] = field(default_factory = set)
    lock: Lock = field(default_factory = Lock)

    def add(self, sqlite_manager: SQLiteManager, /) -> None:
        if not isinstance(sqlite_manager, SQLiteManager):
            raise TypeError(f"argument 'sqlite_manager' must be a 'SQLiteManager', got {type(sqlite_manager).__name__}")

        with self.lock:
            self.managers.add(sqlite_manager)

    def delete(self, sqlite_manager: SQLiteManager, /) -> None:
        if not isinstance(sqlite_manager, SQLiteManager):
            raise TypeError(f"argument 'sqlite_manager' must be a 'SQLiteManager', got {type(sqlite_manager).__name__}")

        with self.lock:
            self.managers.discard(sqlite_manager)

    def close_all(self) -> None:
        with self.lock:
            managers = self.managers.copy()


        errors = []
        for manager in managers:
            try:
                manager.close()

            except Exception as error:
                errors.append(error)

        if errors:
            raise ExceptionGroup("Failed to close some SQLite connections", errors)

connections = Connections()