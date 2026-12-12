from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from conjecture_lab import manifest, records

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """An empty conjecture-lab checkout: lakefile.toml, problems/, an empty status.toml, a
    README with the status table markers, and the real templates/."""
    (tmp_path / "lakefile.toml").write_text('name = "ConjectureLab"\n')
    (tmp_path / "problems").mkdir()
    manifest.write(tmp_path, [])
    (tmp_path / "README.md").write_text(
        f"# Demo\n\n{records.TABLE_BEGIN}\n\n{records.status_table([])}\n\n{records.TABLE_END}\n"
    )
    shutil.copytree(REPO / "templates", tmp_path / "templates")
    return tmp_path
