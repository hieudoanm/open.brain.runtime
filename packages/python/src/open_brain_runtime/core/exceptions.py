"""Structured runtime exceptions."""

from __future__ import annotations


class OpenBrainError(Exception):
    """Base class for all runtime errors."""


class ModelNotFoundError(OpenBrainError):
    """Requested model is not in the registry or not installed."""


class ModelNotInstalledError(OpenBrainError):
    """Model exists in the registry but its checkpoint is not downloaded."""


class AlreadyInstalledError(OpenBrainError):
    """Model is already installed."""


class DownloadError(OpenBrainError):
    """Checkpoint download failed."""


class IntegrityError(OpenBrainError):
    """Downloaded artifact failed verification."""


class DeviceError(OpenBrainError):
    """Requested compute device is unavailable."""


class ModelDependencyError(OpenBrainError):
    """An optional upstream dependency required by a model is missing."""


class ValidationError(OpenBrainError):
    """Input data failed validation against model requirements."""


class NotLoadedError(OpenBrainError):
    """Model is not currently loaded."""


class UnsupportedCapabilityError(OpenBrainError):
    """The model does not support the requested capability."""
