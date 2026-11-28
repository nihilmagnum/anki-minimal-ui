import html
from typing import Any

from anki.sound import AVTag
from aqt import gui_hooks
from aqt.main import AnkiQt
from aqt.reviewer import ReviewerBottomBar
from aqt.sound import MpvManager, av_player
from aqt.utils import tr
from aqt.webview import WebContent

from .web_assets import WebAssets
from .web_commands import WebCommands


class VolumeControl:
    """Ползунок громкости звука карточек на экране повторения."""

    def __init__(
        self, mw: AnkiQt, addon_module: str, *, web_assets: WebAssets, web_commands: WebCommands
    ) -> None:
        self._addon_manager = mw.addonManager
        self._addon_module = addon_module
        self._web_assets = web_assets
        self._web_commands = web_commands

    def install(self) -> None:
        self._web_assets.attach(ReviewerBottomBar, "volume.css")
        self._volume_command = self._web_commands.register(
            "volume", screens=(ReviewerBottomBar,), handler=self._save
        )
        gui_hooks.webview_will_set_content.append(self._add_slider)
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
            f'onchange="{html.escape(self._volume_command.js_call("this.value"))}; this.blur();">'
            "</label>"
        )

    def _save(self, value: str) -> None:
        volume = int(value)
        config = self._config()
        config["volume"] = volume
        self._addon_manager.writeConfig(self._addon_module, config)
        self._apply(volume)

    def _before_play(self, tag: AVTag) -> None:
        self._apply(self._saved_volume())

    def _saved_volume(self) -> int:
        volume: int = self._config()["volume"]
        return volume

    def _config(self) -> dict[str, Any]:
        config = self._addon_manager.getConfig(self._addon_module)
        # настройки по умолчанию лежат в config.json аддона
        assert config is not None
        return config

    @staticmethod
    def _apply(volume: int) -> None:
        for player in av_player.players:
            if isinstance(player, MpvManager):
                player.set_property("volume", volume)  # type: ignore[no-untyped-call]
