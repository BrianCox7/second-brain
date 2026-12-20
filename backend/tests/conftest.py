import pytest

import app.db as db
from app.config import get_settings


@pytest.fixture(autouse=True)
def clear_settings_cache() -> None:
    get_settings.cache_clear()
    db._engine = None
    yield
    get_settings.cache_clear()
