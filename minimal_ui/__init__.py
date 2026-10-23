from aqt import mw

from .activity import ActivityRepository
from .card_background import CardBackground
from .deck_list import DeckListHeader
from .heatmap import Heatmap
from .study_flow import StudyFlow
from .web_assets import WebAssets

WebAssets(mw, addon_module=__name__).install()
StudyFlow(mw).install()
CardBackground(mw).install()
DeckListHeader().install()
Heatmap(mw, activity_repository=ActivityRepository(mw)).install()

# show() и hide() верхней панели в Anki переключают только её CSS-классы,
# поэтому скрытый средствами Qt виджет остаётся скрытым
mw.toolbarWeb.setVisible(False)
