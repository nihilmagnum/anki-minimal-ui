import html
from typing import Any

from anki.sound import AVTag
from aqt import gui_hooks
from aqt.main import AnkiQt
from aqt.reviewer import ReviewerBottomBar
from aqt.sound import MpvManager, av_player
from aqt.utils import tr
from aqt.webview import WebContent


class VolumeControl:
    """Ползунок громкости звука карточек на экране повторения."""

    _VOLUME_COMMAND = "minimal_ui:volume:"

    def __init__(self, mw: AnkiQt, addon_module: str) -> None:
        self._addon_manager = mw.addonManager
        self._addon_module = addon_module

    def install(self) -> None:
        gui_hooks.webview_will_set_content.append(self._add_slider)
        gui_hooks.webview_did_receive_js_message.append(self._on_js_message)
        # mpv создаётся при открытии профиля и может перезапуститься, поэтому громкость
        # выставляется перед каждым воспроизведением
        gui_hooks.av_player_will_play.append(self._before_play)

    def _add_slider(self, web_content: WebContent, context: object | None) -> None:
        if not isinstance(context, ReviewerBottomBar):
            return
        volume = self._saved_volume()
        label = html.escape(tr.deck_config_audio_title())
        web_content.body += (
            f'<label id="volume-control" title="{label}">'
            '<span class="mui-icon mui-speaker"></span>'
            f'<input type="range" min="0" max="100" step="5" value="{volume}" aria-label="{label}" '
            f'style="--fill: {volume}%" '
            "oninput=\"this.style.setProperty('--fill', this.value + '%');\" "
            f"onchange=\"pycmd('{self._VOLUME_COMMAND}' + this.value); this.blur();\">"
            "</label>"
        )

    def _on_js_message(
        self, handled: tuple[bool, Any], message: str, context: object | None
    ) -> tuple[bool, Any]:
        if not isinstance(context, ReviewerBottomBar) or not message.startswith(self._VOLUME_COMMAND):
            return handled
        volume = int(message.removeprefix(self._VOLUME_COMMAND))
        config = self._addon_manager.getConfig(self._addon_module)
        config["volume"] = volume
        self._addon_manager.writeConfig(self._addon_module, config)
        self._apply(volume)
        return True, None

    def _before_play(self, tag: AVTag) -> None:
        self._apply(self._saved_volume())

    def _saved_volume(self) -> int:
        return self._addon_manager.getConfig(self._addon_module)["volume"]

    @staticmethod
    def _apply(volume: int) -> None:
        for player in av_player.players:
            if isinstance(player, MpvManager):
                player.set_property("volume", volume)
