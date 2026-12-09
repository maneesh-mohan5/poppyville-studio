import copy
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from poppyville import config  # noqa: E402
from poppyville.io_utils import load_json  # noqa: E402


@pytest.fixture(scope="session")
def bible():
    return config.load_character_bible(ROOT)


@pytest.fixture(scope="session")
def locations():
    return config.load_locations(ROOT)


@pytest.fixture(scope="session")
def rules():
    return config.load_rules(ROOT)


@pytest.fixture(scope="session")
def pilot_files():
    return config.episode_files(ROOT)


SAMPLE = ROOT / "episodes/episode-101-tube-map-too-radical.json"


def _variant(n: int):
    """The sample story under another internal ID, so tracker tests can hold several records."""
    ep = copy.deepcopy(config.load_episode(SAMPLE))
    if n:
        ep["episode_id"], ep["number"] = f"PV-{n:03d}", n
    return ep


@pytest.fixture()
def story():
    return _variant(0)


@pytest.fixture()
def ep1():
    return _variant(1)


@pytest.fixture()
def ep2():
    return _variant(2)


@pytest.fixture()
def ep3():
    return _variant(3)


@pytest.fixture()
def tmp_repo(tmp_path, monkeypatch):
    """A throwaway copy of the repo data so CLI/tracker tests never touch the real records."""
    for d in ("bible", "stories", "episodes", "config", "records"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=shutil.ignore_patterns("*.md", "*.srt"))
    (tmp_path / "review").mkdir()
    (tmp_path / "stories/episode-history.json").write_text('{"version": 1, "episodes": []}\n')
    (tmp_path / "records/episode_log.json").write_text('{"description": "log", "events": []}\n')
    monkeypatch.setenv("POPPYVILLE_ROOT", str(tmp_path))
    return tmp_path
