# Vision-first Private Game Monitoring Bot

This repository contains the staged design for an authorized monitoring and automation bot for a private Tibia-like client operated in a controlled environment.

The current direction is **screen/state monitoring from the rendered client output**, not a server gameplay API as the primary source. The capture path must still be authorized and implemented through the private client or an officially supported graphics/capture integration. The project does not use anti-cheat evasion, process hiding, code injection, arbitrary memory reads, kernel drivers, credential interception, public/official servers, or attempts to bypass protected capture.

## Current stage

Stage 1 now defines a vision-first architecture and the visual telemetry contract between:

- private game client;
- authorized frame capture adapter;
- computer-vision parser;
- bot/monitoring runtime;
- optional simulator using stored frames for tests.

See:

- [`docs/architecture.md`](docs/architecture.md)
- [`docs/vision-monitoring-contract.md`](docs/vision-monitoring-contract.md)
- [`contracts/vision-events.schema.json`](contracts/vision-events.schema.json)
- [`config/bot.example.yaml`](config/bot.example.yaml)

The older server telemetry contract remains available as an optional integration reference in [`docs/telemetry-contract.md`](docs/telemetry-contract.md) and [`contracts/telemetry.openapi.yaml`](contracts/telemetry.openapi.yaml), but it is no longer the primary design path.
