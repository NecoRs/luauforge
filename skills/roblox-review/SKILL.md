---
name: roblox-review
description: Audit existing Roblox or Luau code before release. Use when the user asks to review, audit, check or harden their scripts, asks whether a system is safe from exploiters, whether it will scale or lag, whether it uses outdated APIs, or whether the game is ready to publish.
---

# Roblox code review

Find what will hurt the live game, prove it, and rank it. Reply in the user's language (Arabic by default); keep code and technical terms in English.

## Steps

1. **Map the system**: entry points, every remote, prompt and detector, every data store write, every per-frame loop. Say what you were not given.
2. **Attack it.** For each entry point, write down what an exploiter sends: wrong type, NaN, negative, another player's item, from across the map, 500 times a second, two at once. Follow the value to where it is used.
3. **Break it without malice**: player leaves mid-yield, respawns mid-action, data store fails, server shuts down, two players act in the same frame.
4. **Cost it**: work per frame and per player, network traffic, what grows over days.
5. **Check the APIs.** List every service member and `Enum` item the code uses, and check each one in the official docs: `https://create.roblox.com/docs/reference/engine/classes/<Class>.md`. Say which ones you could not check.
6. **Drop what you cannot support.** Each finding needs a concrete path from input to damage. Style preferences are not findings.

## Severity

- **Critical** - currency, items or data can be duplicated, stolen or lost; the server can be crashed; purchases are not granted
- **High** - a cheat that spoils the game for others; a leak or loop that degrades live servers
- **Medium** - wrong behaviour in a realistic edge case; deprecated API with a replacement
- **Low** - maintainability that will cost time soon

## Report

Start with a verdict: ready to release, ready after the listed fixes, or not ready. Then, per finding, most severe first:

- **Title and severity** - script and line
- **Scenario** - the exact steps or payload, and the damage
- **Fix** - the code to change, complete for that block

End with what is well done and should stay (brief), what you did not or could not check, and the level: this is a static review unless you ran it.

Change files only if the user asked for fixes, not only for a review.
