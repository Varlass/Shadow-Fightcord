from discord.ext.commands import hybrid_command
from discord.ext.commands import Cog, Context
from typing import TYPE_CHECKING

from lib.render_tools import render


if TYPE_CHECKING:
    from main import MyBot


class CommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.windows = bot.data.windows
        self.windows_context = bot.data.windows_context

    @hybrid_command
    async def main(self, ctx: Context):
        window_context = self.windows_context(user = ctx.author, message = ctx.message)
        await ctx.send(**render(self.windows.main(data = window_context)))


async def setup(bot: MyBot) -> None:
    await bot.add_cog(CommandsCog(bot))