from aqt import mw

from .activity import StudyLog
from .card_background import CardBackground
from .collection import open_collection
from .deck_list import DeckList, DeckOptionsMenu
from .heatmap import Heatmap
from .home_header import HomeHeader
from .session_progress import SessionProgress
from .study_flow import StudyFlow
from .theme import Theme
from .toolbar import HiddenToolbar
from .volume import VolumeControl
from .web_assets import WebAssets
from .web_commands import WebCommands

web_assets = WebAssets(mw, addon_module=__name__)
web_commands = WebCommands()
study_log = StudyLog(lambda: open_collection(mw))

web_assets.install()
web_commands.install()
Theme(web_assets).install()
HiddenToolbar(mw).install()
StudyFlow(mw, web_assets=web_assets, web_commands=web_commands).install()
CardBackground(mw, web_commands=web_commands).install()
VolumeControl(mw, addon_module=__name__, web_assets=web_assets, web_commands=web_commands).install()
DeckList(web_assets=web_assets).install()
DeckOptionsMenu(mw).install()
SessionProgress(mw, web_assets=web_assets).install()
Heatmap(mw, web_assets=web_assets, web_commands=web_commands, study_log=study_log).install()
HomeHeader(mw, web_assets=web_assets, web_commands=web_commands, study_log=study_log).install()
