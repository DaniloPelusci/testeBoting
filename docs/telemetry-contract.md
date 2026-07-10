# Telemetry Contract

## Design principles

Telemetry must be explicit, structured, versioned, and emitted by authorized private server/client code. The bot must never infer core gameplay state through unauthorized memory reads or process inspection.

## Transport options

### WebSocket

Use WebSocket as the primary live transport.

- Endpoint: `ws://localhost:8765/ws/telemetry`
- Message format: JSON
- Producer: private server or private client plugin
- Consumer: bot `WebSocketGameStateProvider`
- Frequency: 2 to 10 snapshots per second, plus event messages when important state changes occur

### REST

Use REST for polling, diagnostics, integration tests, and bootstrap.

- Base URL: `http://localhost:8765`
- Snapshot endpoint: `GET /state/current`
- Health endpoint: `GET /health`
- Version endpoint: `GET /version`

## Versioning

Every message includes:

- `schemaVersion`, starting at `1.0`;
- `sequence`, a monotonically increasing integer;
- `timestamp`, an ISO-8601 UTC timestamp;
- `source`, either `server`, `client`, or `simulator`.

## Snapshot message

A snapshot represents the latest known complete game state.

```json
{
  "type": "snapshot",
  "schemaVersion": "1.0",
  "sequence": 42,
  "timestamp": "2026-07-10T00:00:00Z",
  "source": "server",
  "player": {
    "id": 1001,
    "name": "BotTest",
    "position": { "x": 32000, "y": 32000, "z": 7 },
    "direction": "EAST",
    "health": 850,
    "maxHealth": 1000,
    "mana": 420,
    "maxMana": 600,
    "capacity": 380,
    "experience": 123456,
    "level": 42,
    "targetId": 501,
    "dead": false
  },
  "creatures": [
    {
      "id": 501,
      "name": "Dragon",
      "position": { "x": 32003, "y": 32001, "z": 7 },
      "healthPercent": 65,
      "hostile": true,
      "attackingPlayer": true
    }
  ],
  "loot": [],
  "inventory": [],
  "resources": [],
  "skills": [],
  "map": {
    "knownTiles": [],
    "obstacles": [],
    "walkableAreas": []
  },
  "npcs": [],
  "combat": {
    "inCombat": true,
    "targetId": 501,
    "attackers": [501]
  },
  "messages": [],
  "connectionStatus": "CONNECTED",
  "cooldowns": [],
  "events": []
}
```

## Event message

Events describe changes between snapshots and are useful for audit, reactive logic, and tests.

```json
{
  "type": "event",
  "schemaVersion": "1.0",
  "sequence": 43,
  "timestamp": "2026-07-10T00:00:01Z",
  "source": "server",
  "event": {
    "id": "evt-43",
    "kind": "DAMAGE",
    "entityId": 1001,
    "amount": 120,
    "metadata": {
      "attackerId": 501,
      "damageType": "FIRE"
    }
  }
}
```

## Command channel

Commands should be exposed by the authorized private client, not by direct process manipulation.

- Endpoint: `POST /commands`
- WebSocket alternative: `ws://localhost:8765/ws/commands`
- Commands: `MOVE`, `ATTACK`, `USE_ITEM`, `LOOT`, `STOP`
- Commands include idempotency key, timestamp, actor id, and optional target ids.

Example:

```json
{
  "commandId": "cmd-100",
  "timestamp": "2026-07-10T00:00:02Z",
  "actorId": 1001,
  "type": "ATTACK",
  "payload": {
    "creatureId": 501
  }
}
```

## State completeness policy

The bot should prefer server-provided authoritative fields. If a field is unavailable from the server, the client plugin may provide it. Vision-derived fields must be marked with `source: "vision"` inside their field metadata in future schema versions.
