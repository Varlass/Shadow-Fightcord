from discord import Guild, Intents
from discord.ext.commands import Bot, Context, CommandError, CommandNotFound, BotMissingPermissions, when_mentioned_or
from pathlib import Path
from collections.abc import Generator
from dotenv import load_dotenv
from os import getenv, scandir
load_dotenv()

from data.manager import DataManager
DataManager.init_structure()
from lib.check import IdsList, IdsListCheckFailure

from src.cogs.message_templates import *
from src.info_manager import InfoManager


class MyBot(Bot):
    MY_DIR = Path(__file__).resolve().parent
    COGS_DIR = MY_DIR / "src" / "cogs"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.windows = SchemesMap
        self.info = InfoManager()

    async def on_ready(self):
        for guild in self.guilds:
            if guild.id in IdsList.guilds:
                continue

            await guild.leave()

    async def on_guild_join(self, guild: Guild):
        if guild.id in IdsList.guilds:
            return

        await guild.leave()

    async def on_command_error(self, ctx: Context, error: CommandError):
        error = getattr(error, "original", error) # If 'error' is CommandInvokeError.

        if isinstance(error, BotMissingPermissions):
            await ctx.reply("У меня недостаточно прав для выполнения команды.", mention_author = False, delete_after = 10)
            return

        if isinstance(error, (CommandNotFound, IdsListCheckFailure)):
            return

        await ctx.send(f"Unknown error.\n<@{IdsList.members.Developer}>")
        print(error)


    async def setup_hook(self):
        for file in get_path_files(self.COGS_DIR):
            if file.name.startswith("_") or file.suffix != ".py":
                continue

            module_name = ".".join(file.relative_to(self.MY_DIR).with_suffix("").parts)

            try:
                await self.load_extension(module_name)

            except Exception as error:
                print(f"Failed to load {module_name}: {error}")

def get_path_files(dirirectory: Path) -> Generator[Path, None, None]:
    with scandir(dirirectory) as entries:
        for entry in entries:
            path = Path(entry.path)

            if entry.is_dir():
                yield from get_path_files(path)

            elif entry.is_file():
                yield path


TOKEN = getenv("TOKEN")

prefix = when_mentioned_or("c!", "C!")

intents = Intents.default()
intents.members = True
intents.messages = True
intents.message_content = True

bot = MyBot(command_prefix = prefix, intents = intents, help_command = None, case_insensitive = True)


if __name__ == "__main__":
    try:
        bot.info.start()
        bot.run(TOKEN)

    finally:
        bot.info.end()