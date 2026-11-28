from anki.collection import Collection
from aqt.main import AnkiQt


def open_collection(mw: AnkiQt) -> Collection:
    """Коллекция открытого профиля."""
    # экраны и хуки аддона срабатывают только при открытом профиле
    assert mw.col is not None
    return mw.col
