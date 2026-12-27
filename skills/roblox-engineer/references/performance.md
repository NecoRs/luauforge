# Performance

Sources: `/docs/performance-optimization` (design, identify, improve). Checked 2026-12-23.

## Method

Measure, find the bottleneck, change one thing, measure again on the same scene and device. Report "expected" and "measured" separately, and give the numbers for "measured". Studio runs client and server together, so its memory figures are inflated; confirm on a real low-end phone.

| Symptom | Tool |
| --- | --- |
| Frame spikes, client or server | MicroProfiler, with `debug.profilebegin` / `debug.profileend` labels |
| A slow script | Script Profiler |
| Memory growth | Developer Console: LuaHeap, InstanceCount, PlaceScriptMemory |
| Network load | Developer Console network view, MicroProfiler network mode |
| Draw calls, triangles | Render stats (Shift+F2), Scene Analysis |

Budget at 60 FPS: 16.67 ms per frame, for everything.

## Scripts

- Event-driven first. Per-frame work only for the camera, prediction and visuals.
- One manager loop over N objects, not N scripts with N loops. Spread the work across frames, and update distant NPCs less often.
- Know the complexity: a check of every player against every NPC is O(P x N). Use spatial queries with `OverlapParams` filters or a grid.
- `--!native` and Parallel Luau help CPU-heavy pure computation. They do not help code that mostly touches instances. Profile before and after.

## Memory

- The server lives for days, so small leaks matter most there.
- A connection keeps everything it captures. `Player` objects are not destroyed automatically on leave: enable `Workspace.PlayerCharacterDestroyBehavior`, or destroy them.
- Remove per-player table entries in `PlayerRemoving`.

## Network

- Send changes, not whole states. Send to the players who need it, not `FireAllClients`.
- `UnreliableRemoteEvent` for continuous cosmetic data: 1,000 bytes at most, no order, no delivery promise. Never for state that must arrive.
- Run tweens and VFX on the client; the server sends "effect X at Y". A server-side tween on a part replicates a stream of property changes.
- Attributes suit small state on an instance; remotes suit events.

## Rendering, physics, loading

- StreamingEnabled for anything but small maps, and client code that tolerates parts that are not there yet.
- Reuse meshes and textures, avoid partial transparency, limit shadow-casting lights and particle overdraw. As a mobile starting point, the docs use under 1,000 draw calls and 1,000,000 triangles as an example budget.
- Anchor what does not move. Box or Hull `CollisionFidelity` for props. Turn off `CanCollide`, `CanTouch` and `CanQuery` where unused.
- Pool only objects created many times per second, such as projectiles and damage numbers.
- For product lookups, start calls concurrently: the engine batches `GetProductInfoAsync` and `UserOwnsGamePassAsync` automatically (`/docs/scripting/transparent-batching`).
