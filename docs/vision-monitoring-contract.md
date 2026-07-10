# Vision Monitoring Contract

## Purpose

This contract defines how the private client, capture adapter, computer-vision parser, and bot runtime exchange visual information. It is designed for a project where the important requirement is to understand what is happening on screen.

## Frame source contract

A captured frame is not just pixels. It must include metadata so the parser can normalize the image and audit the source.

```json
{
  "schemaVersion": "1.0",
  "frameId": "frame-000001",
  "timestamp": "2026-07-10T00:00:00Z",
  "source": "client_framebuffer",
  "width": 1920,
  "height": 1080,
  "pixelFormat": "BGR8",
  "scale": 1.0,
  "imageRef": "frames/frame-000001.png"
}
```

Allowed `source` values:

- `client_framebuffer`
- `shared_texture`
- `shared_memory_image`
- `graphics_api`
- `frame_replay`
- `manual_screenshot`

`manual_screenshot` is only acceptable when normal capture is allowed and does not require bypassing protections.

## Region contract

Each frame is split into named regions. Regions are rectangles in frame coordinates after display scaling is normalized.

```json
{
  "frameId": "frame-000001",
  "regions": [
    {
      "name": "HEALTH_BAR",
      "x": 1740,
      "y": 120,
      "width": 140,
      "height": 16,
      "confidence": 0.99
    },
    {
      "name": "GAME_VIEW",
      "x": 320,
      "y": 40,
      "width": 960,
      "height": 704,
      "confidence": 0.98
    }
  ]
}
```

Required region names:

- `GAME_VIEW`
- `MINIMAP`
- `HEALTH_BAR`
- `MANA_BAR`
- `BATTLE_LIST`
- `INVENTORY`
- `CHAT`
- `STATUS_BAR`

## Detection contract

Every parsed element must include a type, source region, bounding box, value, and confidence.

```json
{
  "id": "det-001",
  "frameId": "frame-000001",
  "type": "HEALTH_PERCENT",
  "region": "HEALTH_BAR",
  "bbox": { "x": 1740, "y": 120, "width": 98, "height": 16 },
  "value": 70,
  "confidence": 0.94,
  "method": "color_segmentation"
}
```

Common detection types:

- `HEALTH_PERCENT`
- `MANA_PERCENT`
- `CREATURE_NAME`
- `CREATURE_HEALTH_PERCENT`
- `TARGET_SELECTED`
- `ITEM_VISIBLE`
- `INVENTORY_ITEM_COUNT`
- `MINIMAP_PLAYER_MARKER`
- `CHAT_MESSAGE`
- `CONNECTION_STATUS`
- `DEATH_SCREEN`
- `DAMAGE_TEXT`
- `LOOT_TEXT`

## Visual game state contract

The visual parser promotes detections into a higher-level state used by monitoring and decision logic.

```json
{
  "schemaVersion": "1.0",
  "stateId": "state-000001",
  "frameId": "frame-000001",
  "timestamp": "2026-07-10T00:00:00Z",
  "player": {
    "healthPercent": { "value": 70, "confidence": 0.94 },
    "manaPercent": { "value": 55, "confidence": 0.91 },
    "positionHint": {
      "source": "minimap",
      "x": null,
      "y": null,
      "z": null,
      "confidence": 0.42
    }
  },
  "creatures": [
    {
      "name": { "value": "Dragon", "confidence": 0.88 },
      "healthPercent": { "value": 65, "confidence": 0.82 },
      "screenBox": { "x": 780, "y": 420, "width": 48, "height": 64 },
      "hostile": { "value": true, "confidence": 0.76 }
    }
  ],
  "inventory": [
    {
      "name": { "value": "gold coin", "confidence": 0.86 },
      "count": { "value": 42, "confidence": 0.81 }
    }
  ],
  "messages": [
    {
      "text": { "value": "You lose 120 hitpoints.", "confidence": 0.79 },
      "kind": "DAMAGE"
    }
  ],
  "connectionStatus": { "value": "CONNECTED", "confidence": 0.97 },
  "dead": { "value": false, "confidence": 0.98 }
}
```

## Monitoring event contract

Visual events are generated from state changes and can be stored or consumed by personal monitoring tools.

```json
{
  "schemaVersion": "1.0",
  "eventId": "evt-000001",
  "timestamp": "2026-07-10T00:00:01Z",
  "frameId": "frame-000010",
  "kind": "HEALTH_CHANGED",
  "severity": "INFO",
  "confidence": 0.93,
  "payload": {
    "previousPercent": 80,
    "currentPercent": 70
  }
}
```

Event kinds:

- `HEALTH_CHANGED`
- `MANA_CHANGED`
- `CREATURE_DETECTED`
- `TARGET_CHANGED`
- `LOOT_DETECTED`
- `DAMAGE_DETECTED`
- `CHAT_ALERT`
- `DISCONNECTED`
- `DEATH_DETECTED`
- `LOW_CONFIDENCE_STATE`
- `CAPTURE_FAILED`

## Confidence policy

Every downstream decision must check confidence before acting. Recommended defaults:

- health and mana actions: `>= 0.90`;
- combat target actions: `>= 0.80`;
- loot actions: `>= 0.75`;
- disconnect/death actions: `>= 0.95`;
- monitoring-only alerts: `>= 0.60`.

Low-confidence state should produce monitoring events, not live actions.
