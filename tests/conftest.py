import sys
from pathlib import Path
from types import ModuleType

# anki.collection должен загрузиться раньше остальных модулей anki, иначе их импорт зацикливается
import anki.collection  # noqa: F401

# Пакет аддона при импорте подключается к главному окну Anki, которого в тестах нет,
# поэтому тесты импортируют его модули, не выполняя __init__.py
_addon_package = ModuleType("minimal_ui")
_addon_package.__path__ = [str(Path(__file__).parent.parent / "minimal_ui")]
sys.modules["minimal_ui"] = _addon_package
