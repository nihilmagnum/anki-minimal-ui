from aqt import mw

from .activity import ActivityRepository
from .card_background import CardBackground
from .deck_list import DeckListHeader, DeckOptionsMenu
from .heatmap import Heatmap
from .home_header import HomeHeader
from .session_progress import SessionProgress
from .study_flow import StudyFlow
from .volume import VolumeControl
from .web_assets import WebAssets

WebAssets(mw, addon_module=__name__).install()
StudyFlow(mw).install()
CardBackground(mw).install()
VolumeControl(mw, addon_module=__name__).install()
DeckListHeader().install()
DeckOptionsMenu(mw).install()
SessionProgress(mw).install()
activity_repository = ActivityRepository(mw)
Heatmap(mw, activity_repository=activity_repository).install()
HomeHeader(mw, activity_repository=activity_repository).install()

# show() и hide() верхней панели в Anki переключают только её CSS-классы,
# поэтому скрытый средствами Qt виджет остаётся скрытым
mw.toolbarWeb.setVisible(False)
