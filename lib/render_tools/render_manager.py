__all__ = ["RenderFactory"]

from discord import Interaction, Message
from discord.ext.commands import Context
from typing import Protocol

from .classes import *
from .render_factory import *
# Просто набросок

class TypeManager(Protocol):
    async def send(kwargs: dict):
        ...

    async def edit(kwargs: dict, message: Message):
        ...

class ContextManager:
    def __init__(self, ctx: Context):
        self.ctx = ctx

    async def send(self, kwargs: dict) -> Message:
        return await self.ctx.send(**kwargs)

    async def edit(kwargs: dict, message: Message):
        await message.edit(**kwargs)

class InteractionManager:
    def __init__(self, interaction: Interaction):
        self.interaction = interaction

    async def send(self, kwargs: dict) -> Message:
        try:
            await self.interaction.response.send_message(**kwargs)

        except:
            await self.interaction.followup.send(**kwargs)

    async def edit(kwargs: dict, message: Message):
        await message.edit(**kwargs)


class RenderManager:
    def __init__(self, message_scheme: MessageScheme, context: Context|Interaction):
        self.tools: TypeManager = type_manager[type(context)]
        self.message_scheme: MessageScheme = message_scheme

        self.message: Message = None
        self.pages: list = []


    async def send(self):
        self.message = await self.tools.send(render(self.message_scheme))

    async def edit(self):
        await self.tools.edit(render(self.message_scheme), self.message)


type_manager: dict[object, TypeManager] = {
    Context: ContextManager,
    Interaction: InteractionManager
}