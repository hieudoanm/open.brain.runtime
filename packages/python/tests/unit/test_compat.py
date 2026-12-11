"""Compatibility surface: the legacy ``obr`` command still resolves."""


def test_console_scripts_share_one_app():
    from importlib.metadata import entry_points

    scripts = {
        entry.name: entry.value
        for entry in entry_points(group="console_scripts")
        if entry.name in {"obrian", "obr"}
    }

    assert scripts == {
        "obrian": "obrian.cli.main:app",
        "obr": "obrian.cli.main:app",
    }


def test_open_brain_runtime_alias():
    """The legacy import path resolves to the real ``obrian`` modules."""
    import open_brain_runtime.core.runtime as alias_runtime

    import obrian
    import obrian.core.runtime
    import open_brain_runtime

    assert open_brain_runtime.BrainRuntime is obrian.BrainRuntime
    assert open_brain_runtime.__version__ == obrian.__version__
    assert alias_runtime.BrainRuntime is obrian.core.runtime.BrainRuntime
    assert alias_runtime.BrainRuntime is obrian.BrainRuntime
