from discord.ext.commands import hybrid_command
from discord.ext.commands import Cog, Context
from typing import TYPE_CHECKING

from lib.render_tools import render


if TYPE_CHECKING:
    from main import MyBot


class CommandsCog(Cog):
    def __init__(self, bot: MyBot):
        self.bot = bot
        self.info = bot.info
        self.windows = bot.info.windows
        self.windows_context = bot.info.windows_context

    @hybrid_command
    async def main(self, ctx: Context):
        window_context = self.windows_context(user = ctx.author, message = ctx.message)

        if not self.info.is_player(ctx.author.id):
            return await ctx.send(**render(self.windows.register(data = window_context)))
        
        await ctx.send(**render(self.windows.main(data = window_context)))


async def setup(bot: MyBot) -> None:
    await bot.add_cog(CommandsCog(bot))