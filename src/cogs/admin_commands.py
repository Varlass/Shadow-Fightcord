from discord.ext.commands import hybrid_command, Cog, Context
from typing import TYPE_CHECKING

from src.cogs.render import render_message
from lib.check import white_list, IdsList


if TYPE_CHECKING:
    from main import MyBot


class AdminCommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.windows = bot.windows
        self.info = bot.info

    @hybrid_command()
    @white_list()
    async def ping(self, ctx: Context):
        await render_message(self, ctx, self.windows.ping)


async def setup(bot: MyBot):
    await bot.add_cog(AdminCommandsCog(bot))