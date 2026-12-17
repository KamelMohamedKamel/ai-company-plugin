from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from __PKG__.config import Settings
from __PKG__.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    settings = Settings(database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as test_client:
        yield test_client
