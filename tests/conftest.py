from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from conjecture_lab import manifest, records

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """An empty conjecture-lab checkout: lakefile.toml, problems/, an empty status.toml, a
    README with the markers of the generated parts, and the real templates/."""
    (tmp_path / "lakefile.toml").write_text('name = "ConjectureLab"\n')
    (tmp_path / "problems").mkdir()
    manifest.write(tmp_path, [])
    (tmp_path / "README.md").write_text(
        "\n".join(["# Demo", records.SCORES_BEGIN, records.SCORES_END, records.TABLE_BEGIN, records.TABLE_END, ""])
    )
    records.write_readme(tmp_path, [])
    shutil.copytree(REPO / "templates", tmp_path / "templates")
    return tmp_path
