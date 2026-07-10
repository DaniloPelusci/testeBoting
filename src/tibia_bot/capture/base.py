"""Capture provider interfaces for authorized visual monitoring."""

from __future__ import annotations

from abc import ABC, abstractmethod

from tibia_bot.vision.models import CapturedFrame


class FrameCaptureProvider(ABC):
    """Abstract source of captured frames.

    Implementations must use authorized project-owned capture paths such as a
    client framebuffer export, shared image buffer, supported graphics API, or
    deterministic frame replay. They must not bypass protected capture or read
    arbitrary process memory.
    """

    @abstractmethod
    def next_frame(self) -> CapturedFrame | None:
        """Return the next frame, or None when no frame is currently available."""
