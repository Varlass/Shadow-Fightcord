"""
A package for managing data directories and files.

./data_manager/ — tools for managing directories and files.
./binary_manager/ — tools for managing compilation and compilated files.
./file_manager/ — a unified interface for working with various text-based file formats.
./sql_manager/ — a wrapper around SQLite3 that provides a convenient interface for managing SQLite databases.
"""

from .data_manager import *
#from .binary_manager import *
from .file_manager import *
from .sqlite_manager import *