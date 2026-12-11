import pytest


@pytest.fixture()
def config(tmp_path, monkeypatch):
    monkeypatch.setenv("OPEN_BRAIN_HOME", str(tmp_path / ".open-brain"))
    from open_brain_runtime.core.config import Config

    return Config()
