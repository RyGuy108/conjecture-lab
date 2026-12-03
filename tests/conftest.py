from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """An empty conjecture-lab checkout: lakefile.toml, problems/, and the real templates/."""
    (tmp_path / "lakefile.toml").write_text('name = "ConjectureLab"\n')
    (tmp_path / "problems").mkdir()
    shutil.copytree(REPO / "templates", tmp_path / "templates")
    return tmp_path
