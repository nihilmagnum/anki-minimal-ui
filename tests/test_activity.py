from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path

import pytest
from anki.cards import CardId
from anki.collection import Collection
from anki.decks import DeckId

from minimal_ui.activity import Activity, DueCounts, StudyLog


@pytest.fixture
def collection(tmp_path: Path) -> Iterator[Collection]:
    col = Collection(str(tmp_path / "collection.anki2"))
    yield col
    col.close()


@pytest.fixture
def study_log(collection: Collection) -> StudyLog:
    return StudyLog(lambda: collection)


def add_card(collection: Collection) -> CardId:
    notetype = collection.models.by_name("Basic")
    assert notetype is not None
    note = collection.new_note(notetype)
    note["Front"] = "front"
    collection.add_note(note, DeckId(1))
    return note.card_ids()[0]


def answer_next_card(collection: Collection) -> None:
    card = collection.sched.getCard()
    assert card is not None
    collection.sched.answerCard(card, 3)


def test_streak_continues_from_yesterday_until_today_is_studied() -> None:
    today = date(2026, 11, 29)
    activity = Activity(
        today=today,
        reviews_by_day={today - timedelta(days=1): 5, today - timedelta(days=2): 3, today - timedelta(days=4): 1},
        forecast_by_day={},
    )

    assert activity.streak() == 2


def test_answered_card_is_todays_activity(collection: Collection, study_log: StudyLog) -> None:
    add_card(collection)

    answer_next_card(collection)

    activity = study_log.activity()
    assert activity.reviews_by_day == {activity.today: 1}
    assert activity.streak() == 1


def test_today_study_counts_reviews_and_remaining_cards(collection: Collection, study_log: StudyLog) -> None:
    add_card(collection)
    add_card(collection)

    answer_next_card(collection)

    today_study = study_log.today_study()
    assert today_study.reviews == 1
    assert today_study.due == DueCounts(new=1, learn=1, review=0)


def test_forecast_puts_card_from_filtered_deck_on_its_review_day(collection: Collection, study_log: StudyLog) -> None:
    card_id = add_card(collection)
    collection.sched.set_due_date([card_id], "3")
    filtered_deck = collection.sched.get_or_create_filtered_deck(DeckId(0))
    filtered_deck.name = "Filtered"
    filtered_deck.config.search_terms[0].search = "deck:Default"
    collection.sched.add_or_update_filtered_deck(filtered_deck)
    assert collection.get_card(card_id).odid

    assert study_log.activity().forecast_by_day == {study_log.today() + timedelta(days=3): 1}
