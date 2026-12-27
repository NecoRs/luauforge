-- Run with the Luau CLI from the plugin root: luau tests/RemoteGuard.spec.luau
local RemoteGuard = require("../skills/roblox-engineer/assets/RemoteGuard")

local passed, failed = 0, 0
local function check(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		failed += 1
		print(`FAIL {name}: expected {expected}, got {actual}`)
	end
end

local NAN = 0 / 0

check("finite number", RemoteGuard.isFinite(1.5), true)
check("nan", RemoteGuard.isFinite(NAN), false)
check("inf", RemoteGuard.isFinite(math.huge), false)
check("number as string", RemoteGuard.isFinite("1"), false)

check("range low edge", RemoteGuard.isNumberInRange(0, 0, 10), true)
check("range high edge", RemoteGuard.isNumberInRange(10, 0, 10), true)
check("range above", RemoteGuard.isNumberInRange(10.01, 0, 10), false)
check("range nan", RemoteGuard.isNumberInRange(NAN, 0, 10), false)

check("integer", RemoteGuard.isIntegerInRange(3, 1, 99), true)
check("fraction", RemoteGuard.isIntegerInRange(1.5, 1, 99), false)
check("negative", RemoteGuard.isIntegerInRange(-1, 1, 99), false)
check("integer inf", RemoteGuard.isIntegerInRange(math.huge, 1, math.huge), false)
check("integer nil", RemoteGuard.isIntegerInRange(nil, 1, 99), false)

check("string", RemoteGuard.isShortString("sword", 40), true)
check("empty string", RemoteGuard.isShortString("", 40), false)
check("long string", RemoteGuard.isShortString(string.rep("a", 41), 40), false)
check("invalid utf8", RemoteGuard.isShortString("\xff\xfe", 40), false)
check("arabic counts bytes", RemoteGuard.isShortString("سيف", 5), false)
check("arabic fits", RemoteGuard.isShortString("سيف", 6), true)
check("string as table", RemoteGuard.isShortString({}, 40), false)

local function isId(item: unknown)
	return RemoteGuard.isShortString(item, 10)
end
check("array", RemoteGuard.isArrayOf({ "a", "b" }, 5, isId), true)
check("empty array", RemoteGuard.isArrayOf({}, 5, isId), true)
check("array too long", RemoteGuard.isArrayOf({ "a", "b", "c" }, 2, isId), false)
check("array bad item", RemoteGuard.isArrayOf({ "a", 2 }, 5, isId), false)
check("dictionary", RemoteGuard.isArrayOf({ x = "a" }, 5, isId), false)
check("array with gap", RemoteGuard.isArrayOf({ [1] = "a", [3] = "c" }, 5, isId), false)
check("array not table", RemoteGuard.isArrayOf("a", 5, isId), false)

local clock = 0
local limiter = RemoteGuard.newLimiter(2, 10, function()
	return clock
end)
check("first", limiter:allow(1), true)
check("second", limiter:allow(1), true)
check("burst spent", limiter:allow(1), false)
check("other player unaffected", limiter:allow(2), true)
clock = 4.9
check("not refilled yet", limiter:allow(1), false)
clock = 5.1
check("one token refilled", limiter:allow(1), true)
check("only one refilled", limiter:allow(1), false)
clock = 1000
check("full again 1", limiter:allow(1), true)
check("full again 2", limiter:allow(1), true)
check("capped at capacity", limiter:allow(1), false)
limiter:forget(1)
check("forget resets", limiter:allow(1), true)
check("bad capacity throws", pcall(RemoteGuard.newLimiter, 0, 1), false)

print(`{passed} passed, {failed} failed`)
if failed > 0 then
	error("tests failed")
end
