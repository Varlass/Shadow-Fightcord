from datetime import datetime


class Player:
    def __init__(self, create_at):
        self.create_at: datetime = create_at


class Item:
    def __init__(self, name: str, description: str, item_set: str|None):
        self.name = name
        self.description = description
        self.item_set = item_set

class Helmet(Item):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class Armor(Item):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class Melee(Item):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class Range(Item):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class Fraction:
    ...

class Legion(Fraction):
    ...

class Dynasty(Fraction):
    ...

class Heralds(Fraction):
    ...


ITEM_MAP: dict[str, type] = {
    "helmet": Helmet,
    "armor": Armor,
    "melee": Melee,
    "range": Range
}