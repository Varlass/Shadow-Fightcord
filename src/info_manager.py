from __future__ import annotations
from discord import Member, Message, File
from pathlib import Path
from collections import namedtuple

from data.manager import FileManager, SQLiteManager
from lib.render_tools import (Message as MessageScheme,
                              Embed as EmbedScheme,
                              View as ViewScheme,
                              Button as ButtonScheme,
                              Select as SelectScheme)
from lib.data_tools import text_to_collection
from lib.vocabulary.colors import BLUE

from src.typed_classes import *
from src.cogs._view_funcs import VIEW_MAP, COLOR_MAP
from src.game.objects.general import Player, Item, ITEM_MAP


__all__ = ["InfoManager", "WindowsContext"]


class Files:
    def __new__(cls, *args, **kwargs):
        raise TypeError("Files is a static container")

    # Human-readable and editable files.
    WINDOWS_TEXT: FileManager = FileManager("source/windows.txt")
    ITEMS_TEXT: FileManager = FileManager("source/items.txt")

    # Machine-readable files with serialized data.
    WINDOWS_DATA: FileManager = FileManager("resources/windows.mpk")
    ITEMS_DATA: FileManager = FileManager("resources/items.mpk")

    # Users data.
    PLAYERS: SQLiteManager = SQLiteManager("resources/players.db")

CACHE_TIME = 3600


class InfoManager:
    def __init__(self):
        # Data
        self.windows: dict[str, Windows] = {}
        self.items: Items = {}

        self.windows_context = WindowsContext

        # Cache
        self.players_ids: dict[str, dict[int, int]] = {}
        self.players: dict[int, Player] = {}


    def is_player(self, user_id: str|int) -> bool:
        if isinstance(user_id, int):
            user_id = str(user_id)

        elif not isinstance(user_id, str):
            raise TypeError(f"argument 'user_id' must be a 'str' or 'int', got {type(user_id).__name__}")

        if user_id in self.players_ids:
            return True

        # Поиск id в базе данных. Возвращает True

        return False


    def start(self) -> None:
        self.windows = self.load_windows(Files.WINDOWS_DATA)

        self.load_items(Files.ITEMS_DATA)

    def update(self) -> None:
        self.update_windows(Files.WINDOWS_TEXT, Files.WINDOWS_DATA)
        self.update_items(Files.ITEMS_TEXT, Files.ITEMS_DATA)

    def end(self):
        ... # Сохранение


    def load_windows(self, file: FileManager) -> dict[str, Windows]:
        file_data: dict[str, dict[str, WindowData]] = file.read()
        windows_data: dict[str, Windows] = {}

        for lang, windows in file_data.items():
            lang_windows = {}

            for window_name, window_data in windows.items():
                window_scheme = MessageScheme(
                    content = window_data.get("Content"),

                    embeds = [
                        EmbedScheme(
                            title = embed.get("Title"),
                            description = embed.get("Description"),
                            image = embed.get("Image"),
                            color = BLUE
                        )
                            for embed in window_data.get("EMBEDS")
                    ] if window_data.get("EMBEDS") else [],

                    view = ViewScheme(
                        timeout = CACHE_TIME,

                        buttons = [
                            ButtonScheme(
                                label = button.get("Label"),
                                color = COLOR_MAP[button.get("Color")],
                                callback = VIEW_MAP[button.get("Callback")]
                            )
                            for button in window_data.get("VIEW").get("BUTTONS")
                        ] if window_data.get("VIEW").get("BUTTONS") else [],

                        selects = [
                            SelectScheme(
                                placeholder = select.get("Placeholder"),
                                callback = VIEW_MAP[select.get("Callback")]
                            )
                            for select in window_data.get("VIEW").get("SELECTS")
                        ] if window_data.get("VIEW").get("SELECTS") else []
                    ) if window_data.get("VIEW") else None,

                    files = [
                        File(Path(file_path)) for file_path in window_data.get("FILES")
                    ] if window_data.get("FILES") else []
                )

                lang_windows[window_name.lower()] = window_scheme

            cls = namedtuple("Windows", lang_windows.keys())
            windows_data[lang.lower()] = cls(*lang_windows.items())

        return windows_data

    def load_items(self, file: FileManager) -> None:
        items: dict[str, dict[str, ItemData]] = file.read()
        items_data: dict = {}

        for item_type, item_category in items.items():
            item_class: type = ITEM_MAP[item_type]

            for item_id, item_data in item_category.items():
                item = item_class(
                    item_name = item_data.get("Name"),
                    item_description = item_data.get("Description")
                )
        
                items_data[item_id] = item


    def update_windows(self, read_file: FileManager, write_file: FileManager) -> None:
        new_data: dict = text_to_collection(read_file.read())
        self.load_windows(write_file)
        write_file.write(new_data)

    def update_items(self, read_file: FileManager, write_file: FileManager) -> None:
        new_data: dict = text_to_collection(read_file.read())
        self.load_items(write_file)
        write_file.write(new_data)


class WindowsContext:
    def __init__(self, user: Member, message: Message):
        self.user: Member = user
        self.message: Message = message
        self.pages_history: list[str] = []