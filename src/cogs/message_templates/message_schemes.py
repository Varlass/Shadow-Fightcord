__all__ = ["SchemesMap"]

from src.cogs.message_templates.message_funcs import *
from lib.render_tools.classes import *


class SchemesMap:
    def __new__(cls, *args, **kwargs):
        raise TypeError("'SchemesMap' is a static container")


    login = MessageScheme(

    )

    register = MessageScheme(

    )


    # main windows
    main = MessageScheme(

    )

    roulette = MessageScheme(

    )

    market = MessageScheme(

    )

    inventory = MessageScheme(

    )

    arena = MessageScheme(

    )

    credits = MessageScheme(

    )

    # admin commands
    ping = MessageScheme(
        content = lambda data: f"Pong!\n{round(data.ctx.bot.latency * 1000)} мс`"
    )