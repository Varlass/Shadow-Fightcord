__all__ = ["MessageScheme", 
           "EmbedScheme", "FieldScheme", 
           "ViewScheme", "ButtonScheme",
           "StringSelectScheme", "UserSelectScheme", "RoleSelectScheme", "ChannelSelectScheme", "MentionableSelectScheme",
           "PollScheme", "PollAnswerScheme"]

from dataclasses import dataclass, field
from typing import Sequence, Any, Callable, Literal
from datetime import datetime, timedelta
from discord import (File, GuildSticker, StickerItem, Attachment, AllowedMentions,
                     Message, MessageReference, PartialMessage, Colour, ButtonStyle,
                     Emoji, PartialEmoji, PollLayoutType, SelectOption, User,
                     Role)


EmbedType = Literal["rich", "image", "video", "gifv", "article", "link"]
MISSING = object()


@dataclass(slots = True)
class FieldScheme:
    name: Any
    value: Any
    inline: bool = False

@dataclass(slots = True)
class EmbedScheme:
    color: int|Colour|None = None
    title: Any|None = None
    type: EmbedType = "rich"
    url: Any|None = None
    description: Any|None = None
    timestamp: datetime|None = None

    footer_text: str|None = None
    footer_icon_url: str|None = None

    author_name: str|None = None
    author_url: str|None = None
    author_icon_url: str|None = None

    fields: Sequence[FieldScheme] = field(default_factory = list)


@dataclass(slots = True)
class ButtonScheme:
    label: Any|None = None
    style: ButtonStyle = ButtonStyle.primary
    disabled: bool = False
    custom_id: str|None = None
    url: str|None = None
    emoji: str|Emoji|PartialEmoji|None = None
    row: int|None = None
    sku_id: int|None = None
    id: int|None = None

    callback: Callable

@dataclass(slots = True)
class SelectScheme:
    custom_id: str|None = None
    placeholder: Any|None = None
    min_values: int = 1
    max_values: int = 1
    disabled: bool = False
    row: int|None = None
    id: int|None = None

    callback: Callable

@dataclass(slots = True)
class StringSelectScheme(SelectScheme):
    options: Sequence[SelectOption]|None = field(default_factory = list)

@dataclass(slots=True)
class UserSelectScheme(SelectScheme):
    default_values: Sequence[User]|None = None

@dataclass(slots=True)
class RoleSelectScheme(SelectScheme):
    default_values: Sequence[Role]|None = None

@dataclass(slots=True)
class ChannelSelectScheme(SelectScheme):
    channel_types: Sequence|None = None
    default_values: Sequence|None = None

@dataclass(slots=True)
class MentionableSelectScheme(SelectScheme):
    default_values: Sequence|None = None

@dataclass(slots = True)
class ViewScheme:
    timeout: float|None = 180

    buttons: Sequence[ButtonScheme] = field(default_factory = list)
    selects: Sequence[SelectScheme] = field(default_factory = list)

    interaction_check: Callable|None = None
    on_timeout: Callable|None = None
    on_error: Callable|None = None


@dataclass(slots = True)
class PollAnswerScheme:
    text: Any|None = None
    emoji: str|Emoji|PartialEmoji|None = None

@dataclass(slots = True)
class PollScheme:
    question: Any
    duration: timedelta = timedelta(hours = 24)
    multiple: bool = False
    layout_type: PollLayoutType = PollLayoutType.default

    answers: Sequence[PollAnswerScheme] = field(default_factory = list)


@dataclass(slots = True)
class MessageScheme:
    data: Any = MISSING

    content: str|None = None
    tts: bool = False
    files: Sequence[File] = field(default_factory = list)
    stickers: Sequence[GuildSticker|StickerItem] = field(default_factory = list)
    attachments: Sequence[Attachment] = field(default_factory = list)
    delete_after: float|None = None
    nonce: str|int|None = None
    allowed_mentions: AllowedMentions|None = None
    reference: Message|MessageReference|PartialMessage|None = None
    mention_author: bool|None = None
    embeds: Sequence[EmbedScheme]|EmbedScheme = field(default_factory = list)
    view: ViewScheme|None = None
    suppress_embeds: bool = False
    ephemeral: bool|None = None
    silent: bool = False
    poll: PollScheme|None = None