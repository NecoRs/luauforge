# Security

Source: Creator Hub *Security* section, starting at `/docs/scripting/security/security-tactics`. Checked 2026-12-23.

## What an exploiter controls

Everything on their machine: any replicated LocalScript or ModuleScript can be decompiled, any remote can be fired at any rate with any arguments (only the first `player` argument is genuine), and under the default authority mode they own their character's physics. A client check is user experience, never protection.

Consequences for layout: server logic, secrets, drop tables and unreleased content never go in `ReplicatedStorage`, `Workspace` or `StarterGui`.

## Checklist for every remote

Run the checks in this order, cheapest first, and return early.

1. **Rate** - token bucket per player per action. The engine limit (about 500 requests per second per client, shared by all remotes of a type) protects the network, not your logic.
2. **Type** - `typeof(x)`. An `Instance` argument must be `typeof(x) == "Instance"` **and** `IsDescendantOf` the expected container **and** `IsA` the expected class. A table can imitate an Instance's fields.
3. **Finite** - `math.isfinite(n)`. NaN passes `n < 0` and `n > max` checks because every comparison with NaN is false. Check each component of a `Vector3` or `CFrame`.
4. **Bounds and shape** - integer where required, min and max, string length, array length, no unexpected keys.
5. **Permission** - does this player own the item, belong to the team, have the role?
6. **State** - alive, not already trading, round running, not reloading.
7. **Distance and line of sight** - measured from server-side positions, with a latency tolerance.
8. **Cooldown** - from a server timestamp.

Then act using server values only: price, damage and reward come from server config, looked up by an ID that the client sent.

## Frequent holes

- Yielding between "has enough money" and "take the money". Two requests interleave and both pass. Check and subtract with no yield between them, or hold a per-player lock.
- Trading: lock both inventories, confirm again if either offer changed, then re-validate ownership at commit time.
- `RemoteFunction:InvokeClient` - the client can never answer, which hangs the thread. Use events.
- `ProximityPrompt`, `ClickDetector` and `DragDetector` are remotes in disguise. Only `ProximityPrompt.Triggered` has a server distance check. `ClickDetector` has none. Validate `Enabled`, distance and rate yourself.
- An interactable on an **unanchored** part can be carried to the exploiter through network ownership. Anchor it.
- `Touched` for hits or rewards: the client can fire or suppress it. Use server spatial queries for anything valuable.
- `require` or `InsertService` with an ID that came from a client, and free models that contain scripts.
- Sending the whole profile to all clients. Replicate only to its owner, and only the fields the UI needs.

## Movement and physics

- Competitive game: use the Server Authority model (`server-authority.md`). It removes the class of cheats instead of detecting them.
- Default authority: validate movement with an accumulator over time (not a single-frame speed check), exempt legitimate teleports, and rubber-band before you punish. Lag looks like cheating.
- Device Trust (`/docs/scripting/security/device-trust`) reports how far a joining player's device can be trusted. It is an extra layer; weak validation is still exploitable from a trusted device.

## Consequences

Log first, then correct state, then kick. Ban only on strong or repeated evidence, never on one heuristic.
