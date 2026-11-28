import json
from datetime import date

import anki.lang
import aqt
from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from aqt.main import AnkiQt
from aqt.utils import tr

from .activity import Activity, StudyLog
from .web_assets import WebAssets
from .web_commands import WebCommands


class Heatmap:
    """Тепловая карта активности под списком колод."""

    def __init__(self, mw: AnkiQt, *, web_assets: WebAssets, web_commands: WebCommands, study_log: StudyLog) -> None:
        self._mw = mw
        self._web_assets = web_assets
        self._web_commands = web_commands
        self._study_log = study_log

    def install(self) -> None:
        self._web_assets.attach(DeckBrowser, "heatmap.css", "heatmap.js")
        self._browse_day_command = self._web_commands.register(
            "browse_day", screens=(DeckBrowser,), handler=self._browse_day
        )
        gui_hooks.deck_browser_will_render_content.append(self._append)

    def _append(self, deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
        payload = self._to_json(self._study_log.activity())
        content.stats += (
            '<section id="activity-heatmap" class="mui-surface"></section>'
            "<script>new ActivityHeatmap("
            f'document.getElementById("activity-heatmap"), {payload}).render();</script>'
        )

    def _browse_day(self, day_key: str) -> None:
        day = date.fromisoformat(day_key)
        aqt.dialogs.open("Browser", self._mw, search=(self._search_for(day),))

    def _search_for(self, day: date) -> str:
        offset = (day - self._study_log.today()).days
        # prop:rated отсчитывает прошедшие дни от сегодняшнего (0, -1, ...), prop:due будущие (1, 2, ...)
        return f"prop:due={offset}" if offset > 0 else f"prop:rated={offset}"

    def _to_json(self, activity: Activity) -> str:
        return json.dumps(
            {
                "language": anki.lang.current_lang,
                "browseCommand": self._browse_day_command.prefix,
                "today": activity.today.isoformat(),
                "streak": activity.streak(),
                "reviews": {day.isoformat(): count for day, count in activity.reviews_by_day.items()},
                "forecast": {day.isoformat(): count for day, count in activity.forecast_by_day.items()},
                "reviewPhrases": {
                    count: tr.statistics_reviews(reviews=count) for count in set(activity.reviews_by_day.values())
                },
                "duePhrases": {
                    count: tr.statistics_cards_due(cards=count) for count in set(activity.forecast_by_day.values())
                },
                "labels": {
                    "title": tr.statistics_calendar_title(),
                    "reviews": tr.statistics_reviews_title(),
                    "forecast": tr.statistics_future_due_title(),
                    "viewInBrowser": tr.search_view_in_browser(),
                },
            }
        )
