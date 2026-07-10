"""Deterministic frame replay capture provider for tests and development."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from tibia_bot.capture.base import FrameCaptureProvider
from tibia_bot.vision.models import CapturedFrame


class FrameReplayCapture(FrameCaptureProvider):
    """Returns image files from a directory as replayed frames.

    This provider deliberately avoids live capture. It is the first executable
    path for validating parsers, events, and state-machine behavior using stored
    fixtures from an authorized private client session.
    """

    SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}

    def __init__(self, directory: Path, width: int = 1920, height: int = 1080) -> None:
        self.directory = directory
        self.width = width
        self.height = height
        self._frames = list(self._discover_frames(directory))
        self._index = 0

    def next_frame(self) -> CapturedFrame | None:
        if self._index >= len(self._frames):
            return None
        image_ref = self._frames[self._index]
        frame_number = self._index + 1
        self._index += 1
        return CapturedFrame.replay(
            frame_id=f"frame-{frame_number:06d}",
            image_ref=image_ref,
            width=self.width,
            height=self.height,
        )

    @classmethod
    def _discover_frames(cls, directory: Path) -> Iterable[Path]:
        if not directory.exists():
            return []
        return sorted(
            path
            for path in directory.iterdir()
            if path.is_file() and path.suffix.lower() in cls.SUPPORTED_EXTENSIONS
        )
