import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_engine


@pytest.mark.integration
def test_postgres_connection_round_trip() -> None:
    with Session(get_engine()) as session:
        result = session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1
