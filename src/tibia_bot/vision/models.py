"""Domain models for visual monitoring.

These models intentionally describe authorized frame capture and parsed visual
state. They do not perform process injection, memory reading, or capture bypass.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any


class FrameSource(StrEnum):
    CLIENT_FRAMEBUFFER = "client_framebuffer"
    SHARED_TEXTURE = "shared_texture"
    SHARED_MEMORY_IMAGE = "shared_memory_image"
    GRAPHICS_API = "graphics_api"
    FRAME_REPLAY = "frame_replay"
    MANUAL_SCREENSHOT = "manual_screenshot"


class RegionName(StrEnum):
    GAME_VIEW = "GAME_VIEW"
    MINIMAP = "MINIMAP"
    HEALTH_BAR = "HEALTH_BAR"
    MANA_BAR = "MANA_BAR"
    BATTLE_LIST = "BATTLE_LIST"
    INVENTORY = "INVENTORY"
    CHAT = "CHAT"
    STATUS_BAR = "STATUS_BAR"


class DetectionType(StrEnum):
    HEALTH_PERCENT = "HEALTH_PERCENT"
    MANA_PERCENT = "MANA_PERCENT"
    CREATURE_NAME = "CREATURE_NAME"
    CREATURE_HEALTH_PERCENT = "CREATURE_HEALTH_PERCENT"
    TARGET_SELECTED = "TARGET_SELECTED"
    ITEM_VISIBLE = "ITEM_VISIBLE"
    INVENTORY_ITEM_COUNT = "INVENTORY_ITEM_COUNT"
    MINIMAP_PLAYER_MARKER = "MINIMAP_PLAYER_MARKER"
    CHAT_MESSAGE = "CHAT_MESSAGE"
    CONNECTION_STATUS = "CONNECTION_STATUS"
    DEATH_SCREEN = "DEATH_SCREEN"
    DAMAGE_TEXT = "DAMAGE_TEXT"
    LOOT_TEXT = "LOOT_TEXT"


class VisionEventKind(StrEnum):
    HEALTH_CHANGED = "HEALTH_CHANGED"
    MANA_CHANGED = "MANA_CHANGED"
    CREATURE_DETECTED = "CREATURE_DETECTED"
    TARGET_CHANGED = "TARGET_CHANGED"
    LOOT_DETECTED = "LOOT_DETECTED"
    DAMAGE_DETECTED = "DAMAGE_DETECTED"
    CHAT_ALERT = "CHAT_ALERT"
    DISCONNECTED = "DISCONNECTED"
    DEATH_DETECTED = "DEATH_DETECTED"
    LOW_CONFIDENCE_STATE = "LOW_CONFIDENCE_STATE"
    CAPTURE_FAILED = "CAPTURE_FAILED"


@dataclass(frozen=True)
class BoundingBox:
    x: int
    y: int
    width: int
    height: int

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("bounding boxes must have positive width and height")


@dataclass(frozen=True)
class CapturedFrame:
    frame_id: str
    timestamp: datetime
    source: FrameSource
    width: int
    height: int
    pixel_format: str
    scale: float
    image_ref: Path

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("captured frames must have positive dimensions")
        if self.scale <= 0:
            raise ValueError("captured frames must have a positive scale")

    @classmethod
    def replay(cls, frame_id: str, image_ref: Path, width: int, height: int) -> "CapturedFrame":
        return cls(
            frame_id=frame_id,
            timestamp=datetime.now(timezone.utc),
            source=FrameSource.FRAME_REPLAY,
            width=width,
            height=height,
            pixel_format="BGR8",
            scale=1.0,
            image_ref=image_ref,
        )


@dataclass(frozen=True)
class Region:
    name: RegionName
    bbox: BoundingBox
    confidence: float

    def __post_init__(self) -> None:
        if not 0 <= self.confidence <= 1:
            raise ValueError("region confidence must be between 0 and 1")


@dataclass(frozen=True)
class Detection:
    detection_id: str
    frame_id: str
    detection_type: DetectionType
    region: RegionName
    bbox: BoundingBox
    value: Any
    confidence: float
    method: str

    def __post_init__(self) -> None:
        if not 0 <= self.confidence <= 1:
            raise ValueError("detection confidence must be between 0 and 1")


@dataclass(frozen=True)
class VisionEvent:
    schema_version: str
    event_id: str
    timestamp: datetime
    frame_id: str
    kind: VisionEventKind
    severity: str
    confidence: float
    payload: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.schema_version != "1.0":
            raise ValueError("unsupported vision event schema version")
        if not 0 <= self.confidence <= 1:
            raise ValueError("event confidence must be between 0 and 1")
