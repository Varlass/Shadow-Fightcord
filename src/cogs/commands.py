from discord.ext.commands import hybrid_command
from discord.ext.commands import Cog, Context
from typing import TYPE_CHECKING

from src.cogs.render import render_message


if TYPE_CHECKING:
    from main import MyBot


class CommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.windows = bot.windows
        self.info = bot.info

    @hybrid_command
    async def login(self, ctx: Context):
        await render_message(self, ctx, self.windows.login)


async def setup(bot: MyBot) -> None:
    await bot.add_cog(CommandsCog(bot))