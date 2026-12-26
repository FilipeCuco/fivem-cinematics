-- The arithmetic of the camera and the ways, without the game:   lua5.4 tests/curve.lua   (from the root of the repository)
local root = (arg and arg[1]) or '.'
dofile(root .. '/skills/fivem-cinematics/assets/cinekit/client/curve.lua')
local n = 0
local function ok(v, text) if not v then error('FAILED: ' .. text, 2) end n = n + 1 end
local function near(a, b, e) return math.abs(a - b) < (e or 1e-6) end

local K = { { 0.0, 0.0, 5.0 }, { 1.0, 10.0, 5.0 }, { 2.5, 12.0, 6.0 }, { 4.0, 12.0, 9.0 } }
for _, k in ipairs(K) do local v = Curve.at(K, k[1]) ok(near(v[1], k[2]) and near(v[2], k[3]), 'the curve goes through its keys') end
ok(near(Curve.at(K, -3)[1], 0.0) and near(Curve.at(K, 99)[2], 9.0), 'it stands before the first and after the last key')
local last, speed
for i = 0, 4000 do -- neither the place nor the speed may jump
    local v = Curve.at(K, i / 1000)
    if last then
        local s = (v[1] - last) * 1000
        ok(math.abs(v[1] - last) < 0.03, 'no jump in place')
        if speed then ok(math.abs(s - speed) < 0.2, ('no jump in speed at %.3f'):format(i / 1000)) end
        speed = s
    end
    last = v[1]
end
local R = { { 0.0, 0.0 }, { 1.0, 10.0 }, rest = true }
ok(math.abs(Curve.at(R, 1.0)[1] - Curve.at(R, 0.999)[1]) < 1e-4, 'rest: it comes to a stop')
ok(#Curve.at({ { 0.0, 1.0, 2.0, 3.0 } }, 5)  == 3, 'a single key stands still')

for h = 0, 350, 10 do
    local o = { x = 100.0, y = -50.0, z = 20.0, h = h + 0.0 }
    local p = Curve.place(o, 0.0, 10.0, 1.0)
    local rx, rz = Curve.aim({ x = o.x, y = o.y, z = 21.0 }, p)
    ok(near(rx, 0.0, 1e-6), 'level')
    ok(near(Curve.turned(rz, h), 0.0, 1e-6), 'who faces h looks ahead along y')
    local q = Curve.place(o, 3.0, 4.0, 0.0)
    ok(near(math.sqrt((q.x - o.x) ^ 2 + (q.y - o.y) ^ 2), 5.0), 'distances stay')
end
ok(Curve.aim({ x = 0, y = 0, z = 0 }, { x = 0, y = 1, z = 1 }) > 44.9, 'up is positive')
ok(near(Curve.turned(350.0, 10.0), 20.0) and near(Curve.turned(10.0, 350.0), -20.0), 'the short way round')
for i = 0, 1000 do ok(math.abs(Curve.hand(i / 60, 1.0, 3.0)) < 0.5, 'the hand stays small') end
print(('curves: %d checks passed'):format(n))
