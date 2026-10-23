import json
from datetime import date
from typing import Any

import anki.lang
import aqt
from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from aqt.main import AnkiQt
from aqt.utils import tr

from .activity import Activity, ActivityRepository


class Heatmap:
    """Тепловая карта активности под списком колод."""

    _BROWSE_DAY_COMMAND = "minimal_ui:browse_day:"

    def __init__(self, mw: AnkiQt, activity_repository: ActivityRepository) -> None:
        self._mw = mw
        self._activity_repository = activity_repository

    def install(self) -> None:
        gui_hooks.deck_browser_will_render_content.append(self._append)
        gui_hooks.webview_did_receive_js_message.append(self._on_js_message)

    def _append(self, deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
        payload = self._to_json(self._activity_repository.current())
        content.stats += (
            '<section id="activity-heatmap" class="mui-surface"></section>'
            "<script>new ActivityHeatmap("
            f'document.getElementById("activity-heatmap"), {payload}).render();</script>'
        )

    def _on_js_message(
        self, handled: tuple[bool, Any], message: str, context: object | None
    ) -> tuple[bool, Any]:
        if not isinstance(context, DeckBrowser) or not message.startswith(self._BROWSE_DAY_COMMAND):
            return handled
        day = date.fromisoformat(message.removeprefix(self._BROWSE_DAY_COMMAND))
        aqt.dialogs.open("Browser", self._mw, search=(self._search_for(day),))
        return True, None

    def _search_for(self, day: date) -> str:
        offset = (day - self._activity_repository.today()).days
        # prop:rated отсчитывает прошедшие дни от сегодняшнего (0, -1, ...), prop:due будущие (1, 2, ...)
        return f"prop:due={offset}" if offset > 0 else f"prop:rated={offset}"

    def _to_json(self, activity: Activity) -> str:
        counts = {*activity.reviews_by_day.values(), *activity.forecast_by_day.values()}
        return json.dumps(
            {
                "language": anki.lang.current_lang,
                "browseCommand": self._BROWSE_DAY_COMMAND,
                "today": activity.today.isoformat(),
                "streak": activity.streak(),
                "reviews": {day.isoformat(): count for day, count in activity.reviews_by_day.items()},
                "forecast": {day.isoformat(): count for day, count in activity.forecast_by_day.items()},
                "reviewPhrases": {count: tr.statistics_reviews(reviews=count) for count in counts},
                "legend": {
                    "reviews": tr.statistics_reviews_title(),
                    "forecast": tr.statistics_future_due_title(),
                },
            }
        )
