# Data, purchases and economy

Sources: Creator Hub *Data stores* and *Memory stores* sections, `MarketplaceService` reference. Checked 2026-12-23. Limits change, so re-check the numbers before designing near them.

## DataStore limits

Budgets are **per experience**, and game servers share them with Open Cloud. Older advice that gives "60 + players x 10" per server is out of date.

| Standard store, requests per minute | Limit |
| --- | --- |
| Read | 300 + concurrentUsers x 40 |
| Write | 300 + concurrentUsers x 20 |
| List | 300 + concurrentUsers x 2 |
| Remove | 300 + concurrentUsers x 40 |

- `UpdateAsync` spends from both read and write.
- Per key: 25 MB per minute read, 4 MB per minute write. Value: 4,194,304 characters. Store name, key and scope: 50 characters each.
- Total storage: 500 MB + 1 MB x lifetime users, measured compressed, latest version only. Do not compress it yourself.
- A full queue (30 requests) drops the request with errors 301-306.
- `DataStoreService:SetRateLimitForRequestType` caps one server's share.

## Player data rules

1. One key per player (`User_<UserId>`) for everything that must change together.
2. Load once, keep it in memory, save on an interval, on leave, at shutdown and at purchase. The official sample uses 180 seconds. Add a random offset per player so servers do not save in step.
3. **Session lock.** The lock is written inside the same `UpdateAsync` that reads the data. Without it, a fast rejoin or teleport causes rollbacks and item duplication.
4. **A failed load is not a new player.** Mark the profile as errored and never save it. Block purchases until a load succeeds.
5. Use `UpdateAsync` over `SetAsync` when the write depends on the old value. Return `nil` from the callback to cancel. The callback must not yield.
6. Retry with capped exponential backoff and jitter, **in order per key**. A late retry of an old write overwrites newer data. A failed call may still have been written.
7. `game:BindToClose` saves all players in parallel, with a time limit.
8. Store a `Version` number and migrate step by step with pure functions. Keep the old fields for one release.
9. Player keys follow a static pattern, so that right-to-be-forgotten requests can be automated.

Prefer a maintained library (check its repository's recent activity first) or Roblox's own sample at `/docs/cloud-services/data-stores/player-data-purchasing` over a hand-written session lock. Roblox calls that sample reference code: test it before production. DataStore2 is legacy; do not start with it. Roblox has announced built-in session locking for early 2027, so keep the data layer behind one module.

## Developer products

`MarketplaceService:BindReceiptHandler` is the newer way to handle receipts, and the only one that covers Robux transfers. `ProcessReceipt` still works, receives anything that no bound handler claims, and is what older code uses. Do not grant from `PromptProductPurchaseFinished`: it does not prove payment.

```lua
MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local profile = if player then PlayerData.waitForLoaded(player) else nil
	if not profile then
		return Enum.ReceiptDecision.NotProcessedYet -- redelivered later
	end

	if not profile:hasReceipt(receipt.PurchaseId) then
		local grant = Products[receipt.ProductId]
		if not grant then
			warn(`No grant defined for product {receipt.ProductId}`)
			return Enum.ReceiptDecision.NotProcessedYet
		end
		-- No yield between these two: both land in the same save.
		grant(profile)
		profile:recordReceipt(receipt.PurchaseId)
	end

	-- Processed only after the data store confirms the save.
	return if profile:saveAsync() then Enum.ReceiptDecision.Processed else Enum.ReceiptDecision.NotProcessedYet
end)
```

`PlayerData`, `Products` and the profile methods stand for the project's own data module: write them out in full when you deliver a system. Registering two handlers for one product, or two catch-alls, throws.

## Soft currency

- One server module changes balances. Every change goes through it with a reason, so it can be logged and rate-checked.
- Integers only. Reject non-finite, negative and fractional amounts at that boundary.
- Every reward has an idempotency key (quest ID and period, code, receipt ID) stored in the profile.
- Plan the sinks together with the sources, or inflation decides the balance for you.

## Which service

| Need | Use |
| --- | --- |
| Permanent player data | DataStore |
| Leaderboard | OrderedDataStore, refreshed on an interval |
| Queue, matchmaking, short-lived shared state | MemoryStore (quota 64 KB + 1.2 KB x users, items expire) |
| Notify all servers | MessagingService - best effort, never the only copy of something valuable |
| Secrets | Secrets store with `HttpService:GetSecret`, never in a script |

In Studio, test against a separate test experience. "Enable Studio Access to API Services" on the live game touches real player data.
