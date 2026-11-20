from discord.ext import commands
from discord.ext.commands import Cog, Context
from typing import TYPE_CHECKING

from lib.check import white_list, IdsList
from lib.render_tools import render


if TYPE_CHECKING:
    from main import MyBot


class AdminCommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.windows = bot.data.windows
        self.windows_context = bot.data.windows_context

    @commands.command()
    @white_list()
    async def table(self, ctx: Context):
        await ctx.send(**render(self.windows.admin_table(data = self.windows_context())))


async def setup(bot: MyBot):
    await bot.add_cog(AdminCommandsCog(bot))