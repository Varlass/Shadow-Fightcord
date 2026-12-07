__all__ = ["InfoManager", "WindowsContext"]

from data.manager import FileManager, SQLiteManager
from lib.data_tools import text_to_collection
from src.game.objects.general import Player, Item, ITEM_MAP


class Files:
    def __new__(cls, *args, **kwargs):
        raise TypeError("'Files' is a static container")

    # Human-readable and editable files.
    ITEMS_TEXT: FileManager = FileManager("source/items.txt")

    # Machine-readable files with serialized data.
    ITEMS_DATA: FileManager = FileManager("resources/items.mpk")

    # Users data.
    PLAYERS: SQLiteManager = SQLiteManager("resources/players.db")

CACHE_TIME = 3600


class InfoManager:
    def __init__(self):
        # Data
        self.items: dict = {}

        # Cache
        self.players_ids: dict[str, dict[str, int]] = {} # {platform: {platform_id: self_id}}
        self.players: dict[int, Player] = {} # {self_id: Player()}