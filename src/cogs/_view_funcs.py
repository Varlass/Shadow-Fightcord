__all__ = ["VIEW_MAP", "COLOR_MAP"]


from discord import Interaction, TextStyle, ButtonStyle
from discord.ui import Modal, TextInput
from typing import Callable

from src.typed_classes import ButtonColor


async def open_window(self, interaction: Interaction):
    ...

async def registration_button(self, interaction: Interaction):
    ...

async def login_button(self, interaction: Interaction):
    ...


class RegistrationModal(Modal):
    def __init__(self, lang_data):
        super().__init__(title = lang_data["title"])

        self.add_item(TextInput(label = lang_data["id_data"], style = TextStyle.short))
        self.add_item(TextInput(label = lang_data["server_data"], style = TextStyle.short))


VIEW_MAP: dict[str, Callable] = {
    "admin_table": ...,
    "open_window": open_window,
    "registration_button": registration_button,
    "login_button": login_button,
}

COLOR_MAP: dict[ButtonColor, int] = {
    "green": ButtonStyle.green,
    "blurple": ButtonStyle.blurple,
    "red": ButtonStyle.red,
    "grey": ButtonStyle.grey
}