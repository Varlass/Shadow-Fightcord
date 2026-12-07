__all__ = ["render_message", "MessageContext"]

from discord.ext.commands import Context
from typing import TYPE_CHECKING

from lib.render_tools import render


if TYPE_CHECKING:
    from main import MyBot
    from lib.render_tools import MessageScheme

async def render_message(bot: MyBot, ctx: Context, window: MessageScheme):
    message_context = MessageContext(bot, ctx)

    await ctx.send(**render(window(data = message_context)))


class MessageContext:
    def __init__(self, bot: MyBot, ctx: Context):
        self.bot = bot
        self.ctx: Context = ctx
        self.pages: list[MessageScheme] = []