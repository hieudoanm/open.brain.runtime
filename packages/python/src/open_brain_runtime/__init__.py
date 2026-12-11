"""Backward-compatible alias for the pre-rename ``obrian`` package.

``import open_brain_runtime`` exposes the same public API as ``obrian``.
Submodule imports (``open_brain_runtime.core.runtime`` etc.) resolve to the
*same* module objects as ``obrian.*`` — a meta-path finder maps the alias
prefix onto the real package, so classes and singletons are never duplicated.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import sys

from obrian import *  # noqa: F401,F403  (re-export the public API)
from obrian import __all__ as __all__
from obrian import __version__ as __version__

_PREFIX = "open_brain_runtime"
_REAL = "obrian"


class _AliasLoader(importlib.abc.Loader):
    """Load the real ``obrian.*`` module under the alias name."""

    def __init__(self, real_name: str) -> None:
        self._real_name = real_name

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> object:
        return importlib.import_module(self._real_name)

    def exec_module(self, module: object) -> None:
        pass  # the real module was already executed under its own name


class _AliasFinder(importlib.abc.MetaPathFinder):
    """Resolve ``open_brain_runtime[.*]`` to the matching ``obrian[.*]``."""

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if fullname != _PREFIX and not fullname.startswith(_PREFIX + "."):
            return None
        real_name = _REAL + fullname[len(_PREFIX) :]
        try:
            spec = importlib.util.find_spec(real_name)
        except (ImportError, AttributeError, ValueError):
            return None
        if spec is None or spec.loader is None:
            return None
        return importlib.util.spec_from_loader(fullname, _AliasLoader(real_name))


if not any(isinstance(f, _AliasFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _AliasFinder())
