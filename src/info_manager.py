from __future__ import annotations
from discord import Member, Message
from collections import namedtuple
from typing import Protocol, TypedDict

from data.manager import FileManager, SQLiteManager
from lib.render_tools import (Message as MessageScheme,
                              Embed as EmbedScheme,
                              View as ViewScheme,
                              Button as ButtonScheme,
                              Select as SelectScheme)
from lib.data_tools import text_to_collection
from lib.vocabulary.colors import BLUE

from src.cogs._button_funcs import VIEW_MAP
from src.game.objects.general import Item, Player, ITEM_MAP


__all__ = ["InfoManager", "WindowsContext"]


FILES = {# Текстовые файлы, редактируемые разработчиком.
         "WINDOWS_TEXT": FileManager("windows.txt"),
         "ITEMS_TEXT": FileManager("items.txt"),
         # Информационные файлы, основное хранилище информации о игровых обьектах.
         "WINDOWS_DATA": FileManager("windows.mpk"),
         "ITEMS_DATA": FileManager("items.mpk"),
         "PLAYERS": SQLiteManager("players.db")}
CACHE_TIME = 3600


class InfoManager:
    def __init__(self):
        # Data
        self.windows: Windows
        self.items: Items = {}

        self.windows_context = WindowsContext

        # Cache
        self.players_ids: dict[str, dict[int, int]] = {}
        self.players: dict[int, Player] = {}


    def start(self) -> None:
        self.load_windows(FILES["WINDOWS_DATA"])
        self.load_items(FILES["ITEMS_DATA"])

    def update(self) -> None:
        self.update_windows(FILES["WINDOWS_TEXT"], FILES["WINDOWS_DATA"])
        self.update_items(FILES["ITEMS_TEXT"], FILES["ITEMS_DATA"])

    def end(self):
        ... # Сохранение


    def load_windows(self, file: FileManager) -> None:
        windows: dict[str, WindowData] = file.read()
        windows_data: dict = {}

        for window_name, window_data in windows.items():
            window = MessageScheme(
                content = window_data.get("Content"),
                embeds = [
                    EmbedScheme(
                        title = embed.get("Title"),
                        description = embed.get("Description"),
                        image = embed.get("Image"),
                        color = BLUE
                    )
                        for embed in window_data.get("EMBEDS")
                ],
                view = ViewScheme(
                    timeout = CACHE_TIME,
                    buttons = [
                        ButtonScheme(
                            label = button.get("Label"),
                            callback = VIEW_MAP[button.get("Callback")]
                        )
                        for button in window_data.get("VIEW").get("BUTTONS")
                    ],
                    selects = [
                        SelectScheme(
                            placeholder = select.get("Placeholder"),
                            callback = VIEW_MAP[select.get("Callback")]
                        )
                        for select in window_data.get("VIEW").get("SELECTS")
                    ]
                ),
                files = [

                ]
            )

            windows_data[window_name.lower()] = window

        cls = namedtuple("Windows", windows_data.keys())
        self.windows = cls(*windows_data.values())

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


class Windows(Protocol):
    def __getattr__(self, name: str) -> MessageScheme:
        ...

class Items(Protocol):
    ...

class Embed(TypedDict):
    Title: str
    Description: str
    Image: str

class View(TypedDict):
    BUTTONS: list[Button]
    SELECTS: list[Select]

class Button(TypedDict):
    Label: str
    Callback: str

class Select(TypedDict):
    Placeholder: str
    Callback: str

class WindowData(TypedDict):
    Content: str
    EMBEDS: list[Embed]
    VIEW: View

class ItemData(TypedDict):
    Name: str
    Description: str