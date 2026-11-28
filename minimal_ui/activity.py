from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta

from anki.collection import Collection
from anki.consts import (
    QUEUE_TYPE_DAY_LEARN_RELEARN,
    QUEUE_TYPE_REV,
    REVLOG_CRAM,
    REVLOG_LRN,
    REVLOG_RELRN,
    REVLOG_REV,
)
from anki.dbproxy import DBProxy


@dataclass(frozen=True, kw_only=True)
class Activity:
    """Повторения по дням и прогноз повторений на будущие дни."""

    today: date
    reviews_by_day: Mapping[date, int]
    forecast_by_day: Mapping[date, int]

    def streak(self) -> int:
        """Число дней подряд с повторениями."""
        # пока сегодня не занимались, серия ещё не прервана и считается со вчера
        day = self.today if self.reviews_by_day.get(self.today) else self.today - timedelta(days=1)
        streak = 0
        while self.reviews_by_day.get(day):
            streak += 1
            day -= timedelta(days=1)
        return streak


@dataclass(frozen=True, kw_only=True)
class DueCounts:
    """Карточки, которые осталось пройти сегодня."""

    new: int
    learn: int
    review: int

    def nothing_left(self) -> bool:
        return not (self.new or self.learn or self.review)


@dataclass(frozen=True, kw_only=True)
class TodayStudy:
    """Итоги сегодняшнего дня."""

    reviews: int
    studied: timedelta
    due: DueCounts


class StudyLog:
    """Журнал занятий открытой коллекции."""

    _STUDY_REVLOG_TYPES = (REVLOG_LRN, REVLOG_REV, REVLOG_RELRN, REVLOG_CRAM)

    def __init__(self, collection: Callable[[], Collection]) -> None:
        self._collection = collection

    def today(self) -> date:
        return date.fromtimestamp(self._collection().sched.day_cutoff) - timedelta(days=1)

    def activity(self) -> Activity:
        today = self.today()
        return Activity(
            today=today,
            reviews_by_day=self._reviews_by_day(),
            forecast_by_day=self._forecast_by_day(today),
        )

    def today_study(self) -> TodayStudy:
        col = self._collection()
        today_start_ms = (col.sched.day_cutoff - 86400) * 1000
        [[reviews, studied_ms]] = self._db().all(
            "select count(), coalesce(sum(time), 0) from revlog where id >= ? and type in (?, ?, ?, ?)",
            today_start_ms,
            *self._STUDY_REVLOG_TYPES,
        )
        all_decks = col.sched.deck_due_tree()
        return TodayStudy(
            reviews=reviews,
            studied=timedelta(milliseconds=studied_ms),
            due=DueCounts(new=all_decks.new_count, learn=all_decks.learn_count, review=all_decks.review_count),
        )

    def _reviews_by_day(self) -> Mapping[date, int]:
        rollover_seconds = self._collection().get_preferences().scheduling.rollover * 3600
        rows = self._db().all(
            "select strftime('%Y-%m-%d', id / 1000 - ?, 'unixepoch', 'localtime') as day, count() "
            "from revlog where type in (?, ?, ?, ?) group by day",
            rollover_seconds,
            *self._STUDY_REVLOG_TYPES,
        )
        return {date.fromisoformat(day): count for day, count in rows}

    def _forecast_by_day(self, today: date) -> Mapping[date, int]:
        sched_today = self._collection().sched.today
        # у карточки в фильтрованной колоде due хранит её место в колоде, а дату повторения odue
        rows = self._db().all(
            "select (case when odid then odue else due end) as due_day, count() from cards "
            "where queue in (?, ?) group by due_day having due_day > ?",
            QUEUE_TYPE_REV,
            QUEUE_TYPE_DAY_LEARN_RELEARN,
            sched_today,
        )
        return {today + timedelta(days=due_day - sched_today): count for due_day, count in rows}

    def _db(self) -> DBProxy:
        db = self._collection().db
        assert db is not None
        return db
