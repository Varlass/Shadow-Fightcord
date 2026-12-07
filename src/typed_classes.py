from typing import TYPE_CHECKING, Protocol, TypedDict, Literal, NotRequired


if TYPE_CHECKING:
    from lib.render_tools.render_factory import Message as MessageScheme


ButtonColor = Literal[
    "green",
    "blurple",
    "red",
    "grey"
]

SelectType = Literal[
    "channels",
    "users"
]


# Структура переменной с окнами в рантайме.
class Windows(Protocol):
    def __getattr__(self, name: str) -> MessageScheme:
        ...

# Структура переменной с предметами в рантайме.
class Items(Protocol):
    ...


# Структура файла с окнами.
class Embed(TypedDict):
    Title: NotRequired[str]
    Description: NotRequired[str]
    Image: NotRequired[str]

class Button(TypedDict):
    Label: str
    Color: ButtonColor
    Callback: str

class Select(TypedDict):
    Placeholder: str
    Type: SelectType
    Callback: str

class View(TypedDict):
    BUTTONS: NotRequired[list[Button]]
    SELECTS: NotRequired[list[Select]]

class WindowData(TypedDict):
    Content: NotRequired[str]
    EMBEDS: NotRequired[list[Embed]]
    VIEW: NotRequired[View]

class WindowsFile(TypedDict):
    RU: dict[str, WindowData]
    EN: dict[str, WindowData]

# Структура файла с предметами.
class ItemData(TypedDict):
    Name: str
    Description: str