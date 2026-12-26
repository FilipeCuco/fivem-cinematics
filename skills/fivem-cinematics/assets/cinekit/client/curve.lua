-- Curves and directions. Only arithmetic: tests/curve.lua runs this file without the game.
Curve = {}
local unpack, atan = table.unpack or unpack, math.atan2 or math.atan -- Lua 5.4 in FiveM, older ones in tests

--- a smooth way through keys { t, a, b, c, ... }: any number of values. keys.rest = true lets it come to a stop at the last key
function Curve.at(keys, t)
    local n = #keys
    if n == 1 or t <= keys[1][1] then return { unpack(keys[1], 2) } end
    if t >= keys[n][1] then return { unpack(keys[n], 2) } end
    local i = 1
    while t > keys[i + 1][1] do i = i + 1 end
    local a, b = keys[i], keys[i + 1]
    local dt = b[1] - a[1]
    local u = (t - a[1]) / dt
    local function slope(j, c)
        if j == 1 then return (keys[2][c] - keys[1][c]) / (keys[2][1] - keys[1][1]) end
        if j == n then return keys.rest and 0.0 or (keys[n][c] - keys[n - 1][c]) / (keys[n][1] - keys[n - 1][1]) end
        return (keys[j + 1][c] - keys[j - 1][c]) / (keys[j + 1][1] - keys[j - 1][1])
    end
    local out = {}
    for c = 2, #a do
        local m0, m1 = slope(i, c) * dt, slope(i + 1, c) * dt
        out[c - 1] = (2 * u ^ 3 - 3 * u ^ 2 + 1) * a[c] + (u ^ 3 - 2 * u ^ 2 + u) * m0 + (-2 * u ^ 3 + 3 * u ^ 2) * b[c] + (u ^ 3 - u ^ 2) * m1
    end
    return out
end

--- pitch and heading of a camera at `from` that looks at `to`
function Curve.aim(from, to)
    local x, y, z = to.x - from.x, to.y - from.y, to.z - from.z
    local flat = math.sqrt(x * x + y * y)
    return math.deg(atan(z, flat)), math.deg(atan(-x, y))
end

--- the short way round from one heading to another, -180 to 180
function Curve.turned(a, b) return (b - a + 540.0) % 360.0 - 180.0 end

--- a point of a turned space: x to the right, y ahead, seen by somebody at `o` who faces o.h
function Curve.place(o, x, y, z)
    local r = math.rad(o.h or 0.0)
    return { x = o.x + x * math.cos(r) - y * math.sin(r), y = o.y + x * math.sin(r) + y * math.cos(r), z = o.z + (z or 0.0) }
end

--- a hand that breathes: three slow waves, never the same twice in a shot. t in seconds of the film, k = strength
function Curve.hand(t, k, seed)
    return k * (math.sin(t * 6.9 + seed) * 0.30 + math.sin(t * 14.3 + seed * 2.1) * 0.14 + math.sin(t * 25.0 + seed * 3.7) * 0.05)
end
