# Vision-first Architecture Proposal

## Goal

Build an authorized bot and monitoring system that observes what is happening on the private client screen, converts frames into structured visual state, and then uses that state for personal monitoring, training automation, or farming logic inside a controlled private environment.

The primary source is the rendered client output. A server/client telemetry API can still be useful later, but this design starts from visual capture because the project goal is to monitor what appears on screen.

## Safety boundaries

The capture and automation layers must not:

- evade anti-cheat systems;
- hide the bot from the private client or server;
- inject code into third-party processes;
- connect to public or official servers;
- read arbitrary process memory;
- use kernel drivers;
- break encryption;
- intercept credentials;
- bypass protected capture mechanisms.

Because the client is private and controlled, capture should be implemented by the client itself or by an officially supported graphics/capture API. If traditional Print Screen returns a black frame, the project should not try to bypass that protection. Instead, it should add an authorized capture path to the private client.

## Preferred visual acquisition order

1. Client-owned capture endpoint that exports frames or UI regions.
2. Client-owned shared framebuffer or shared texture.
3. Client-owned backbuffer copy before frame presentation.
4. Client-owned auxiliary telemetry window containing visual/state overlays.
5. Official OS or graphics capture API supported by the private client.
6. Stored frame replay for tests.
7. Traditional screenshot only when it works normally and is explicitly allowed.

## Component diagram

```mermaid
flowchart LR
    C[Private Game Client] -->|authorized frame output| CAP[Frame Capture Adapter]
    CAP --> REG[Region Normalizer]
    REG --> CV[Computer Vision Parser]
    TPL[Template Cache] --> CV
    OCR[OCR Adapter] --> CV
    CV --> VSP[Visual State Provider]
    VSP --> MON[Monitoring Event Bus]
    VSP --> SM[State Machine]
    CFG[YAML Config] --> CAP
    CFG --> REG
    CFG --> CV
    CFG --> SM
    SM --> DEC[Decision Engine]
    DEC --> NAV[Navigation Engine]
    DEC --> COMBAT[Combat Engine]
    DEC --> LOOT[Loot Engine]
    DEC --> SAFE[Safety Controller]
    SAFE --> AE[Action Executor]
    DEC --> LOG[Structured JSON Logs]
    REP[Frame Replay Simulator] --> CAP
```

## Runtime modules

### Frame Capture Adapter

Captures frames from an authorized source and returns images plus metadata. Implementations planned:

- `ClientFramebufferCapture`: receives a frame exported directly by the private client;
- `SharedMemoryFrameCapture`: reads a project-owned shared image buffer written by the client;
- `GraphicsApiFrameCapture`: uses an officially supported OS/graphics API when the client allows it;
- `FrameReplayCapture`: loads recorded frames for deterministic tests.

### Region Normalizer

Splits every frame into stable regions and normalizes scale, offsets, color space, and resolution. Required regions:

- `GAME_VIEW`
- `MINIMAP`
- `HEALTH_BAR`
- `MANA_BAR`
- `BATTLE_LIST`
- `INVENTORY`
- `CHAT`
- `STATUS_BAR`

### Computer Vision Parser

Extracts structured state from visual regions using OpenCV and optional OCR:

- template matching for icons, creatures, item sprites, buttons, and status indicators;
- color segmentation for health/mana bars and highlighted tiles;
- simple OCR for numbers and short labels only;
- fixed-region parsing for battle list, inventory, chat, and status bar;
- scale-tolerant template matching with cached templates;
- confidence scores for every extracted field.

### Visual State Provider

Converts parser results into a `VisualGameState`. The state must include both the interpreted value and confidence/source metadata so the decision layer can ignore low-confidence observations.

### Monitoring Event Bus

Publishes visual events such as player health changed, mana changed, new creature visible, target changed, loot detected, damage text detected, chat alert detected, disconnected, dead, or stuck.

### Decision Engine

Evaluates visual observations, confidence scores, configured route, detected risk, resource counts, and connection/death state. It should support observation-only mode before any live control is enabled.

### State Machine

The bot uses the same high-level states, but transitions are driven by visual state:

- `INITIALIZING`
- `IDLE`
- `PATROLLING`
- `SEARCHING_TARGET`
- `APPROACHING_TARGET`
- `ATTACKING`
- `LOOTING`
- `HEALING`
- `REFILLING`
- `RETURNING_TO_ROUTE`
- `ESCAPING`
- `STUCK`
- `DISCONNECTED`
- `DEAD`
- `STOPPED`
- `ERROR`

Each transition must define the required visual evidence and minimum confidence. Example: entering `HEALING` requires a recognized health bar below the configured threshold with confidence above the configured minimum.

### Action Executor

For monitoring-only use, the action executor can be disabled. For authorized private-client automation, commands must go through a client-owned command API or explicit input adapter controlled by the project. It must never rely on hidden injection or memory manipulation.

### Safety Controller

Adds emergency stop, observation mode, simulation mode, max runtime, action rate limit, confidence gate, state timeout, death shutdown, repeated disconnect shutdown, error budget, and structured JSON audit logs.

## Initial directory plan

```text
config/
  bot.example.yaml
contracts/
  vision-events.schema.json
  telemetry.openapi.yaml
assets/
  templates/
  sample_frames/
docs/
  architecture.md
  vision-monitoring-contract.md
  telemetry-contract.md
src/
  tibia_bot/
    capture/
    vision/
    state/
    decision/
    navigation/
    combat/
    loot/
    resources/
    safety/
    action/
tests/
  unit/
  integration/
```

## Implementation stages

1. Vision-first architecture and visual contracts.
2. Frame replay simulator and sample-frame fixtures.
3. Domain models for frames, regions, detections, and visual game state.
4. Region normalizer and template cache.
5. Health/mana/status parsing.
6. Battle-list and minimap parsing.
7. State machine driven by visual confidence.
8. Monitoring event bus and structured logs.
9. Optional authorized client command integration.
10. Unit and integration tests with recorded frames.
