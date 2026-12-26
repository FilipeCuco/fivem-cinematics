-- Plays a film shot by shot for a recorder: black, the set is built, black opens, the shot runs in slow motion, black again.
-- Every shot is told back to the server with its times, so that the cutting script finds it in the recording.
local K, busy, stop, log, shots, began = Stage.kit, false, false, {}, {}, 0
local cam, dark

Stage.note = function(text) log[#log + 1] = text print('^3cinekit: ' .. text .. '^0') end
local function guarded(what, fn, ...) local ok, err = pcall(fn, ...) if not ok then Stage.note(('%s: %s'):format(what, err)) end return ok, err end

-- ---------------------------------------------------------------- the player: unseen, safe, standing still; afterwards back where they were
local home
function K.player(on) -- shows the player for shots in which they act themselves
    local me = PlayerPedId() Stage.seen = on
    FreezeEntityPosition(me, not on)
end
local function hide(spot)
    local me = PlayerPedId() local c = GetEntityCoords(me)
    home = { c.x, c.y, c.z, GetEntityHeading(me) }
    SetEntityInvincible(me, true) SetPlayerInvincible(PlayerId(), true) FreezeEntityPosition(me, true)
    -- the world is only loaded around the player, so they have to be near; frozen, or they fall through ground that is not there yet
    local w = K.place(spot[1], spot[2], spot[3] or 0.0)
    if #(c - vector3(w.x, w.y, w.z)) > 4.0 then
        SetEntityCoords(me, w.x, w.y, w.z, false, false, false, false)
        local limit = GetNetworkTime() + 9000
        while GetNetworkTime() < limit and not HasCollisionLoadedAroundEntity(me) do RequestCollisionAtCoord(w.x, w.y, w.z) Wait(0) end
        Wait(2500)
        local z, ok = K.ground(w) if ok then SetEntityCoords(me, w.x, w.y, z, false, false, false, false) else Stage.note('no ground where the player waits: choose another film.player') end
    end
end
local function back()
    local me = PlayerPedId()
    if home then FreezeEntityPosition(me, true) SetEntityCoords(me, home[1], home[2], home[3] - 1.0, false, false, false, false) SetEntityHeading(me, home[4]) Wait(2500) end
    FreezeEntityPosition(me, false) SetEntityInvincible(me, false) SetPlayerInvincible(PlayerId(), false) SetEntityVisible(me, true, false)
    home, Stage.seen = nil, nil
end

-- ---------------------------------------------------------------- the camera
-- keys { t, ex, ey, ez, ax, ay, az, fov, roll }: where it stands and what it looks at, or see = function(k, t) return eye, aim, fov, roll end
local function put(s, t)
    local e, a, fov, roll
    if s.see then e, a, fov, roll = s.see(K, t)
    else local c = Curve.at(s.cam, t) e, a, fov, roll = K.place(c[1], c[2], c[3]), K.place(c[4], c[5], c[6]), c[7], c[8] end
    local rx, rz = Curve.aim(e, a)
    local h, j = s.hand or 0.0, 0.0
    if s.jolt and t > s.jolt[1] then j = s.jolt[2] * math.exp(-(t - s.jolt[1]) * 5.0) end
    SetCamCoord(cam, e.x, e.y, e.z)
    SetCamRot(cam, rx + Curve.hand(t, h, 1.0) + j * math.sin(t * 47.0), (roll or 0.0) + Curve.hand(t, h * 0.8, 4.0) + j * math.sin(t * 39.0 + 1.0), rz + Curve.hand(t, h, 7.0) + j * math.sin(t * 43.0 + 2.0), 2)
    SetCamFov(cam, (fov or 50.0) + 0.0)
    if s.depth then -- metres that are sharp before and behind what the camera looks at
        local d = s.focus or #(vector3(e.x, e.y, e.z) - vector3(a.x, a.y, a.z))
        SetCamUseShallowDofMode(cam, true) SetUseHiDof() SetCamNearDof(cam, math.max(0.05, d - s.depth)) SetCamFarDof(cam, d + s.depth) SetCamDofStrength(cam, 0.8)
    else SetCamUseShallowDofMode(cam, false) end
    if not IsCamRendering(cam) then SetCamActive(cam, true) RenderScriptCams(true, false, 0, true, false) end -- other resources like to switch it off
    SetFocusPosAndVel(e.x, e.y, e.z, 0.0, 0.0, 0.0)
end

local function picture(s, t, black)
    Stage.world() Stage.frame(t + (s.from or 0.0))
    if s.tick then s.tick(K, t) end
    put(s, t)
    if not Stage.seen then SetEntityLocallyInvisible(PlayerPedId()) end
    if black then DrawRect(0.5, 0.5, 1.5, 1.5, 0, 0, 0, 255) end
end

-- ---------------------------------------------------------------- one shot
local function roll(name, s, len, slow)
    if s.set then guarded(name .. ' set', s.set, K) end
    Stage.sweep()
    local limit = GetNetworkTime() + 9000 while not Words.ready() and GetNetworkTime() < limit do Wait(0) end
    local t, done = -(s.warm or 0.4), {}
    local function events() for i, e in ipairs(s.at or {}) do if not done[i] and t >= e[1] then done[i] = true CreateThread(function() guarded(name .. ' event ' .. i, e[2], K) end) end end end
    dark = false
    -- the world is already moving when the black opens
    while t < 0.0 and not stop do if t > -0.12 then SetTimeScale(1.0 / slow) end events() picture(s, t, true) Wait(0) t = t + GetFrameTime() end
    SetTimeScale(1.0 / slow) t = 0.0
    local from = GetNetworkTime()
    while t < len and not stop do events() picture(s, t) Wait(0) t = t + GetFrameTime() end
    shots[#shots + 1] = { name = name, len = len, slow = slow, start = from - began, ms = GetNetworkTime() - from }
    SetTimeScale(1.0) dark = true
    if s.after then guarded(name .. ' after', s.after, K) end
end

-- ---------------------------------------------------------------- a whole film
local function run(id, film, source, only, slow)
    busy, stop, log, shots = true, false, {}, {}
    local env = setmetatable({}, { __index = _G })
    local fn, err = load(source, '=films/' .. film .. '.lua', 't', env)
    local ok, f = false, err if fn then ok, f = pcall(fn) end
    if not ok or type(f) ~= 'table' then Stage.note(tostring(f)) else
        local names, beat = {}, f.bpm and 60.0 / f.bpm or 1.0
        for _, n in ipairs(f.order or {}) do if not only or only[n] then names[#names + 1] = n end end
        Stage.origin = { x = f.origin.x + 0.0, y = f.origin.y + 0.0, z = f.origin.z + 0.0, h = (f.origin.h or 0.0) + 0.0 }
        cam = CreateCam('DEFAULT_SCRIPTED_CAMERA', true) SetCamActive(cam, true) RenderScriptCams(true, false, 0, true, false)
        dark, began = true, GetNetworkTime()
        CreateThread(function() while busy do if dark then Stage.world() DrawRect(0.5, 0.5, 1.5, 1.5, 0, 0, 0, 255) if not Stage.seen then SetEntityLocallyInvisible(PlayerPedId()) end end Wait(0) end end)
        hide(f.player or { 0.0, -12.0 })
        if slow ~= 1 then exports[GetCurrentResourceName()]:Pace(f.fps or 60) end
        Wait(700)
        for _, n in ipairs(names) do
            local s = f.shots[n]
            if stop then break end
            if not s then Stage.note('no shot ' .. n) else
                local len = (s.beats and s.beats * beat or s.seconds or 2.0) + (f.handles or 0.22) -- a little longer than needed, for the cut
                if not guarded(n, roll, n, s, len, slow or s.slow or 4) then SetTimeScale(1.0) dark = true end
                Wait(500)
            end
        end
        exports[GetCurrentResourceName()]:Pace(0) SetTimeScale(1.0)
        guarded('close', Stage.close) ClearFocus()
        guarded('player', back)
        RenderScriptCams(false, false, 0, true, false) DestroyCam(cam, false)
    end
    busy = false
    TriggerServerEvent('cinekit:done', id, { film = film, fps = type(f) == 'table' and f.fps or 60, shots = shots, notes = log, stopped = stop })
end

RegisterNetEvent('cinekit:film', function(id, film, source, only, slow)
    if busy then return TriggerServerEvent('cinekit:done', id, { film = film, shots = {}, notes = { 'another film is running' } }) end
    CreateThread(function() run(id, film, source, only, slow) end)
end)
RegisterNetEvent('cinekit:stop', function() stop = true end)
AddEventHandler('onResourceStop', function(r)
    if r ~= GetCurrentResourceName() then return end
    SetTimeScale(1.0)
    if busy then pcall(Stage.close) local me = PlayerPedId() FreezeEntityPosition(me, false) SetEntityInvincible(me, false) SetPlayerInvincible(PlayerId(), false) if home then SetEntityCoords(me, home[1], home[2], home[3] - 1.0, false, false, false, false) end RenderScriptCams(false, false, 0, true, false) end
end)
