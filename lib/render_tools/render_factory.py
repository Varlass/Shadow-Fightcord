__all__ = ["render"]

from typing import Sequence, Any, Callable
from copy import deepcopy
from dataclasses import is_dataclass, fields
from discord import Embed, Interaction, Poll
from discord.ui import (View, Button,
                        Select, UserSelect, RoleSelect, ChannelSelect, MentionableSelect)

from .classes import (MessageScheme,
                      EmbedScheme, FieldScheme,
                      ViewScheme, ButtonScheme, SelectScheme,
                      StringSelectScheme, UserSelectScheme, RoleSelectScheme, ChannelSelectScheme, MentionableSelectScheme,
                      PollScheme,
                      MISSING)


TEMPLATE_CLASSES = (
    MessageScheme,
    EmbedScheme, FieldScheme,
    ViewScheme, ButtonScheme, SelectScheme,
    PollScheme
)
IGNORE_LIST = frozenset({
    "data",
    "type",
    "callback",
    "interaction_check",
    "on_timeout",
    "on_error"
})


def render(message_scheme: MessageScheme, *, activate: bool = True) -> dict:
    if message_scheme.data is not MISSING and activate:
        message_scheme = activation(message_scheme, message_scheme.data)

    result = {
        "content": message_scheme.content,
        "tts": message_scheme.tts,
        "files": message_scheme.files,
        "stickers": message_scheme.stickers,
        "attachments": message_scheme.attachments,
        "delete_after": message_scheme.delete_after,
        "nonce": message_scheme.nonce,
        "embeds": embed_factory(message_scheme.embeds)
        if message_scheme.embeds else None,
        "view": ViewFactory(message_scheme.view, message_scheme.data)
        if message_scheme.view is not None else None,
        "suppress_embeds": message_scheme.suppress_embeds,
        "silent": message_scheme.silent,
        "poll": poll_factory(message_scheme.poll)
        if message_scheme.poll is not None else None
    }

    optional = {
        "allowed_mentions": message_scheme.allowed_mentions,
        "reference": message_scheme.reference,
        "mention_author": message_scheme.mention_author,
        "ephemeral": message_scheme.ephemeral
    }

    result.update({key: value
                   for key, value in optional.items()
                   if value is not None})

    return result


def activation(message_scheme: MessageScheme, data: Any,
               ignore_list: Sequence = IGNORE_LIST, template_classes: tuple = TEMPLATE_CLASSES) -> MessageScheme:
    message_scheme = deepcopy(message_scheme)
    message_scheme.data = data

    return _activation(message_scheme, data, ignore_list, template_classes)

def _activation(obj: object, data: Any, ignore_list: Sequence, template_classes: tuple):
    if is_dataclass(obj) and isinstance(obj, template_classes):
        for field in fields(obj):
            if field.name in ignore_list:
                continue

            value = getattr(obj, field.name)
            setattr(obj, field.name, _activation(value, data, ignore_list, template_classes))

        return obj

    if isinstance(obj, (list, tuple, set, frozenset)):
        return [_activation(item, data, ignore_list, template_classes) for item in obj]

    if callable(obj):
        return obj(data)

    return obj


def embed_factory(embeds_scheme: Sequence[EmbedScheme]|EmbedScheme) -> list[Embed]:
    result: list[Embed] = []

    if isinstance(embeds_scheme, EmbedScheme):
        embeds_scheme = [embeds_scheme]

    for embed_scheme in embeds_scheme:
        embed = Embed(
            color = embed_scheme.color,
            title = embed_scheme.title,
            type = embed_scheme.type,
            url = embed_scheme.url,
            description = embed_scheme.description,
            timestamp = embed_scheme.timestamp
        )

        if (embed_scheme.footer_text is not None or
            embed_scheme.footer_icon_url is not None):
            embed.set_footer(
                text = embed_scheme.footer_text,
                icon_url = embed_scheme.footer_icon_url
            )

        if (embed_scheme.author_name is not None or
            embed_scheme.author_url is not None or
            embed_scheme.author_icon_url is not None):
            embed.set_author(
                name = embed_scheme.author_name,
                url = embed_scheme.author_url,
                icon_url = embed_scheme.author_icon_url
            )

        for field in embed_scheme.fields:
            embed.add_field(
                name = field.name,
                value = field.value,
                inline = field.inline
            )

        result.append(embed)

    return result


class ButtonFactory(Button):
    def __init__(self, button: ButtonScheme, data: Any):
        super().__init__(style = button.style,
                         label = button.label,
                         disabled = button.disabled,
                         custom_id = button.custom_id,
                         url = button.url,
                         emoji = button.emoji,
                         row = button.row,
                         sku_id = button.sku_id,
                         id = button.id)
        self.button = button

        if data is not MISSING:
            self.data = data

    async def callback(self, interaction: Interaction):
        return await self.button.callback(self, interaction)

class SelectFactory:
    async def callback(self, interaction: Interaction):
        return await self._callback(self, interaction)

class StringSelectFactory(SelectFactory, Select):
    def __init__(self, select: dict, callback: Callable, data: Any):
        super().__init__(**select)
        self._callback = callback
        self.data = data

class UserSelectFactory(SelectFactory, UserSelect,):
    def __init__(self, select: dict, callback: Callable, data: Any):
        super().__init__(**select)
        self._callback = callback
        self.data = data

class RoleSelectFactory(SelectFactory, RoleSelect):
    def __init__(self, select: dict, callback: Callable, data: Any):
        super().__init__(**select)
        self._callback = callback
        self.data = data

class ChannelSelectFactory(SelectFactory, ChannelSelect):
    def __init__(self, select: dict, callback: Callable, data: Any):
        super().__init__(**select)
        self._callback = callback
        self.data = data

class MentionableSelectFactory(SelectFactory, MentionableSelect):
    def __init__(self, select: dict, callback: Callable, data: Any):
        super().__init__(**select)
        self._callback = callback
        self.data = data

def add_select(select: SelectScheme, data: Any) -> SelectFactory:
    select_map = {
        StringSelectScheme: StringSelectFactory,
        UserSelectScheme: UserSelectFactory,
        RoleSelectScheme: RoleSelectFactory,
        ChannelSelectScheme: ChannelSelectFactory,
        MentionableSelectScheme: MentionableSelectFactory
    }

    for select_type, select_class in select_map.items():
        if isinstance(select, select_type):
            kwargs = {
                "placeholder": select.placeholder,
                "min_values": select.min_values,
                "max_values": select.max_values,
                "disabled": select.disabled,
                "row": select.row,
                "id": select.id
            }

            if select.custom_id is not None:
                kwargs["custom_id"] = select.custom_id

            options = getattr(select, "options", None)
            if options is not None:
                kwargs["options"] = options

            default_values = getattr(select, "default_values", None)
            if default_values is not None:
                kwargs["default_values"] = default_values

            channel_types = getattr(select, "channel_types", None)
            if channel_types is not None:
                kwargs["channel_types"] = channel_types

            return select_class(kwargs, select.callback, kwargs)

    raise TypeError(f"unsupported select type: {select.__class__.__name__}")

class ViewFactory(View):
    def __init__(self, view: ViewScheme, data: Any):
        super().__init__(timeout = view.timeout)
        if view.interaction_check is not None:
            async def interaction_check(interaction: Interaction):
                return await view.interaction_check(self, interaction)

            self.interaction_check = interaction_check

        if view.on_timeout is not None:
            async def on_timeout():
                return await view.on_timeout(self)

            self.on_timeout = on_timeout

        if view.on_error is not None:
            async def on_error(interaction: Interaction, error, item):
                return await view.on_error(self, interaction, error, item)

            self.on_error = on_error

        for button in view.buttons:
            self.add_item(ButtonFactory(button, data))

        for select in view.selects:
            self.add_item(add_select(select, data))


def poll_factory(poll_scheme: PollScheme) -> Poll:
    poll = Poll(
        question = poll_scheme.question,
        duration = poll_scheme.duration,
        multiple = poll_scheme.multiple,
        layout_type = poll_scheme.layout_type
    )

    for answer in poll_scheme.answers:
        poll.add_answer(
            text = answer.text,
            emoji = answer.emoji
        )

    return poll