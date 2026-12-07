from discord import Interaction, TextStyle
from discord.ui import Modal, TextInput
from typing import TYPE_CHECKING, Protocol


if TYPE_CHECKING:
    from discord import ButtonStyle, Emoji, PartialEmoji
    from lib.render_tools import ViewScheme, ButtonScheme
    from src.cogs.render import MessageContext

class Self(Protocol):
    label: str|None
    style: ButtonStyle
    custom_id: str|None
    url: str|None
    disabled: bool
    emoji: str|Emoji|PartialEmoji|None
    row: int|None
    id: int|None
    parent: ViewScheme
    view: ViewScheme

    button: ButtonScheme
    data: MessageContext


async def open_window(self: Self, interaction: Interaction):
    ...

async def registration_button(self: Self, interaction: Interaction):
    ...

async def login_button(self: Self, interaction: Interaction):
    ...


class RegistrationModal(Modal):
    def __init__(self, lang_data):
        super().__init__(title = lang_data["title"])

        self.add_item(TextInput(label = lang_data["id_data"], style = TextStyle.short))
        self.add_item(TextInput(label = lang_data["server_data"], style = TextStyle.short))