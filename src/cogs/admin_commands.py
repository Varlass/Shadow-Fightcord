from discord.ext.commands import hybrid_command, Cog, Context
from typing import TYPE_CHECKING

from lib.check import white_list, IdsList
from lib.render_tools import render


if TYPE_CHECKING:
    from main import MyBot


class AdminCommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.info = bot.info
        self.windows = bot.info.windows
        self.windows_context = bot.info.windows_context

    @hybrid_command()
    @white_list()
    async def ping(self, ctx: Context):
        await ctx.send(f"Pong!\n`{round(ctx.bot.latency * 1000)} мс`")


async def setup(bot: MyBot):
    await bot.add_cog(AdminCommandsCog(bot))