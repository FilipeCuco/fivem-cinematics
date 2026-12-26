-- The set: people, vehicles, things, light, weather. Everything exists only for the player who films, and goes away again.
-- Places are given in the space of the film: x to the right, y ahead, seen from film.origin; `turn` is added to the heading of the origin.
Stage = {}
local S = Stage
local K = {} -- what a film gets: every function of the kit
S.kit = K

local peds, cars, props, fx, lamps, sky = {}, {}, {}, {}, {}, {}
S.cars, S.lamps, S.sky = cars, lamps, sky
S.origin = { x = 0.0, y = 0.0, z = 0.0, h = 0.0 }

local function note(text, ...) S.note(select('#', ...) > 0 and text:format(...) or text) end
local function away(e) if e and DoesEntityExist(e) then SetEntityAsMissionEntity(e, true, true) DeleteEntity(e) end end
local function heading(turn) return (S.origin.h + (turn or 0.0)) % 360.0 end

-- ---------------------------------------------------------------- places and loading
function K.place(x, y, z) return Curve.place(S.origin, x + 0.0, y + 0.0, z or 0.0) end
--- the ground below a point of the world; the height of the point when nothing is loaded there
function K.ground(w) local ok, z = GetGroundZFor_3dCoord(w.x, w.y, w.z + 3.0, false) return ok and z or w.z, ok end
local function onGround(x, y) local w = K.place(x, y) w.z = K.ground(w) return w end
function K.wait(seconds) Wait(math.floor(seconds * 1000)) end

local function until_(seconds, fn) local limit = GetNetworkTime() + seconds * 1000 while not fn() do if GetNetworkTime() > limit then return false end Wait(0) end return true end
function K.model(name)
    local hash = type(name) == 'number' and name or joaat(name)
    if not IsModelInCdimage(hash) then return note('no model %s', tostring(name)) end
    RequestModel(hash)
    if not until_(15, function() return HasModelLoaded(hash) end) then return note('model %s does not load', tostring(name)) end
    return hash
end
local function clip(dict)
    if not DoesAnimDictExist(dict) then return note('no animation %s', dict) end
    RequestAnimDict(dict)
    return until_(8, function() return HasAnimDictLoaded(dict) end) or note('animation %s does not load', dict)
end

-- ---------------------------------------------------------------- people
K.clips = { -- short names for what is needed most: dictionary, clip, what is held
    listen = { 'amb@world_human_hang_out_street@male_c@idle_a', 'idle_b' }, crossed = { 'amb@world_human_hang_out_street@female_arms_crossed@base', 'base' },
    guard = { 'amb@world_human_stand_guard@male@idle_a', 'idle_a' }, look = { 'amb@world_human_cop_idles@male@idle_a', 'idle_b' },
    call = { 'cellphone@', 'cellphone_call_listen_base', 'phone' }, text = { 'cellphone@', 'cellphone_text_read_base', 'phone' }, film = { 'amb@world_human_mobile_film_shocking@male@base', 'base', 'phone' },
    smoke = { 'amb@world_human_smoking@male@male_a@base', 'base', 'cigarette' }, cheer = { 'amb@world_human_cheering@male_a', 'base' }, hands = { 'missminuteman_1ig_2', 'handsup_base' },
    kneel = { 'random@arrests@busted', 'idle_a' }, cower = { 'amb@code_human_cower@male@base', 'base' }, fix = { 'mini@repair', 'fixing_a_ped' }, atm = { 'amb@prop_human_atm@male@idle_a', 'idle_a' },
}
local HELD = { phone = 'prop_npc_phone_02', cigarette = 'prop_cs_ciggy_01' }

--- plays a clip: a short name of K.clips, or { dictionary, clip }. o = { phase = 0..1, flag = 1 (loop) | 2 (stays at the end) | 49 (upper body) }
function K.play(id, what, o)
    local p, c = peds[id], type(what) == 'table' and what or K.clips[what]
    if not p or not c then return note('cannot play %s for %s', tostring(what), tostring(id)) end
    if not clip(c[1]) then return end
    o = o or {}
    p.doing = { c[1], c[2], o.flag or 1 }
    TaskPlayAnim(p.ent, c[1], c[2], o.blend or 8.0, -8.0, -1, o.flag or 1, o.phase or math.random() * 0.9, false, false, false)
    if c[3] and not p.held then K.hold(id, HELD[c[3]] or c[3], 28422) end
end
--- something in the hand. It belongs to the person: whoever is put again or taken away loses it, so nothing is left hanging in the air
function K.hold(id, model, bone, at, turn)
    local p, h = peds[id], K.model(model)
    if not p or not h then return end
    away(p.held)
    at, turn = at or { 0.0, 0.0, 0.0 }, turn or { 0.0, 0.0, 0.0 }
    p.held = CreateObject(h, 0.0, 0.0, 0.0, false, false, false)
    SetEntityCollision(p.held, false, false)
    AttachEntityToEntity(p.held, p.ent, GetPedBoneIndex(p.ent, bone or 57005), at[1], at[2], at[3], turn[1], turn[2], turn[3], true, true, false, true, 1, true)
end
--- puts a person on their mark. o = { clip, scenario, weapon, dress = function(ped), calm = false to let them react }
--- model 'me' is a copy of the player's own character
function K.ped(id, model, x, y, turn, o)
    o = o or {}
    local w, p = onGround(x, y), peds[id]
    if p and (p.model ~= model or not DoesEntityExist(p.ent)) then K.gone(id) p = nil end
    if not p then
        local e
        if model == 'me' then e = ClonePed(PlayerPedId(), false, false, true)
        else local h = K.model(model) if not h then return end e = CreatePed(4, h, w.x, w.y, w.z, heading(turn), false, false) SetPedDefaultComponentVariation(e) end
        p = { ent = e, model = model } peds[id] = p
        SetEntityAsMissionEntity(e, true, true)
    end
    local e = p.ent
    away(p.held) p.held, p.doing, p.calm = nil, nil, o.calm ~= false
    SetEntityVisible(e, true, false) ResetEntityAlpha(e)
    ClearPedTasksImmediately(e)
    if IsPedInAnyVehicle(e, true) then SetEntityCoords(e, w.x, w.y, w.z, false, false, false, false) end
    SetEntityCoords(e, w.x, w.y, w.z, false, false, false, false) SetEntityHeading(e, heading(turn))
    SetEntityInvincible(e, true) SetPedCanRagdoll(e, o.calm == false)
    SetBlockingOfNonTemporaryEvents(e, o.calm ~= false)
    if o.calm ~= false then SetEntityProofs(e, true, true, true, true, true, true, true, true) end
    RemoveAllPedWeapons(e, true)
    if o.weapon then GiveWeaponToPed(e, joaat(o.weapon), 200, false, true) SetCurrentPedWeapon(e, joaat(o.weapon), true) end
    if o.dress then o.dress(e) end
    if o.clip then K.play(id, o.clip, o) elseif o.scenario then TaskStartScenarioInPlace(e, o.scenario, 0, true) end
    return e
end
function K.entity(id) return peds[id] and peds[id].ent or cars[id] and cars[id].ent or props[id] end
function K.gone(...) for _, id in ipairs({ ... }) do local p = peds[id] if p then away(p.held) away(p.ent) peds[id] = nil end if props[id] then away(props[id]) props[id] = nil end K.nocar(id) end end
--- goes to a mark: speed 1 walks, 2 runs, 3 sprints
function K.go(id, x, y, speed, turn) local p, w = peds[id], onGround(x, y) if p then p.doing = nil TaskGoStraightToCoord(p.ent, w.x, w.y, w.z, (speed or 1) + 0.0, -1, heading(turn), 0.1) end end
function K.look(id, x, y, z) local p, w = peds[id], K.place(x, y, z or 1.4) if p then TaskLookAtCoord(p.ent, w.x, w.y, w.z, -1, 2048, 3) end end
function K.turn(id, x, y) local p, w = peds[id], K.place(x, y) if p then TaskTurnPedToFaceCoord(p.ent, w.x, w.y, w.z, 900) end end
function K.aim(id, x, y, z) local p, w = peds[id], K.place(x, y, z or 1.3) if p then p.doing = nil TaskAimGunAtCoord(p.ent, w.x, w.y, w.z, -1, true, true) end end
--- into a vehicle: seat -1 drives, 0 beside, 1 and 2 behind
function K.sit(id, car, seat) local p, c = peds[id], cars[car] if p and c then SetPedIntoVehicle(p.ent, c.ent, seat or -1) if (seat or -1) == -1 then c.driver = p.ent end end end
function K.out(id) local p = peds[id] if p then TaskLeaveVehicle(p.ent, GetVehiclePedIsIn(p.ent, false), 256) end end

-- ---------------------------------------------------------------- things
function K.prop(id, model, x, y, turn, z)
    if props[id] then away(props[id]) end
    local h, w = K.model(model), onGround(x, y) if not h then return end
    local e = CreateObject(h, w.x, w.y, w.z + (z or 0.0), false, false, false)
    SetEntityHeading(e, heading(turn)) if not z then PlaceObjectOnGroundProperly(e) end FreezeEntityPosition(e, true) SetEntityAsMissionEntity(e, true, true)
    props[id] = e
    return e
end

-- ---------------------------------------------------------------- vehicles
--- o = { x, y, turn, colour = { r, g, b }, neon, plate, tint, lights = 'high' | 'low' | false, siren, dress = function(vehicle) }
function K.car(id, model, o)
    o = o or {}
    local c = cars[id]
    if c and (c.model ~= model or not DoesEntityExist(c.ent)) then K.nocar(id) c = nil end
    if not c then
        local h, w = K.model(model), onGround(o.x or 0.0, o.y or 0.0) if not h then return end
        c = { ent = CreateVehicle(h, w.x, w.y, w.z + 0.5, heading(o.turn), false, false), model = model } cars[id] = c
        SetEntityAsMissionEntity(c.ent, true, true) SetVehicleHasBeenOwnedByPlayer(c.ent, true)
    end
    local v = c.ent
    SetVehicleFixed(v) SetVehicleModKit(v, 0) SetVehicleDirtLevel(v, 0.0) SetEntityInvincible(v, true)
    for i = 0, 5 do SetVehicleDoorShut(v, i, true) end
    if o.colour then SetVehicleCustomPrimaryColour(v, table.unpack(o.colour)) SetVehicleCustomSecondaryColour(v, table.unpack(o.colour)) end
    if o.plate then SetVehicleNumberPlateText(v, o.plate) end
    if o.tint then SetVehicleWindowTint(v, 1) end
    if o.neon then for i = 0, 3 do SetVehicleNeonLightEnabled(v, i, true) end SetVehicleNeonLightsColour(v, table.unpack(o.neon)) end
    SetVehicleEngineOn(v, true, true, false) SetVehicleKeepEngineOnWhenAbandoned(v, true)
    SetVehicleLights(v, o.lights == false and 1 or 2) SetVehicleFullbeam(v, o.lights ~= 'low' and o.lights ~= false)
    SetVehicleSiren(v, o.siren == true) SetVehicleHasMutedSirens(v, true)
    if o.dress then o.dress(v) end
    c.way = nil
    if o.x then K.park(id, o.x, o.y, o.turn) end
    return v
end
function K.nocar(id) local c = cars[id] if c then for k, p in pairs(peds) do if DoesEntityExist(p.ent) and GetVehiclePedIsIn(p.ent, false) == c.ent then away(p.held) away(p.ent) peds[k] = nil end end away(c.driver) away(c.ent) cars[id] = nil end end
function K.park(id, x, y, turn)
    local c, w = cars[id], onGround(x, y) if not c then return end
    c.way, c.now = nil, nil
    SetEntityCoords(c.ent, w.x, w.y, w.z + 0.3, false, false, false, false) SetEntityRotation(c.ent, 0.0, 0.0, heading(turn), 2, true) SetEntityVelocity(c.ent, 0.0, 0.0, 0.0) SetVehicleOnGroundProperly(c.ent) SetVehicleHandbrake(c.ent, true)
end
function K.door(id, n, open) local c = cars[id] if c then if open == false then SetVehicleDoorShut(c.ent, n, false) else SetVehicleDoorOpen(c.ent, n, false, true) end end end
local function driver(c, model)
    if c.driver and DoesEntityExist(c.driver) and GetVehiclePedIsIn(c.driver, false) == c.ent then return end
    local h, e = K.model(model or 'a_m_y_business_02'), GetEntityCoords(c.ent) if not h then return end
    c.driver = CreatePed(4, h, e.x, e.y, e.z, 0.0, false, false) SetEntityAsMissionEntity(c.driver, true, true) SetBlockingOfNonTemporaryEvents(c.driver, true) SetEntityInvincible(c.driver, true) SetPedIntoVehicle(c.driver, c.ent, -1)
end
function K.driver(id, model) local c = cars[id] if c then driver(c, model) end end

--- a way: keys { t, x, y, turn } in seconds of the shot. The physics of the game drives: gravity, springs, tyres and wheels are real,
--- the kit only gives the speed and the turning rate that lead to the next point. o = { driver = model, steer = keys, brake = second, rest = true }
function K.way(id, keys, o)
    local c = cars[id] if not c then return note('no vehicle %s', tostring(id)) end
    o = o or {}
    if o.rest then keys.rest = true end
    for _, k in ipairs(keys) do
        local w = K.place(k[2], k[3])
        if not until_(5, function() RequestCollisionAtCoord(w.x, w.y, w.z) local _, ok = K.ground(w) return ok end) then note('no ground under the way of %s at %.1f, %.1f', id, k[2], k[3]) end
    end
    driver(c, o.driver) -- without somebody at the wheel the game locks the wheels
    SetVehicleHandbrake(c.ent, false) FreezeEntityPosition(c.ent, false) SetEntityHasGravity(c.ent, true) SetVehicleGravity(c.ent, true)
    c.way, c.o, c.rolling, c.now = keys, o, nil, nil
end
local function drive(c, t)
    local v, dt = c.ent, math.max(0.0004, GetFrameTime())
    local a, b = Curve.at(c.way, t), Curve.at(c.way, t + dt)
    local p, q, h, g = K.place(a[1], a[2]), K.place(b[1], b[2]), heading(a[3]), heading(b[3])
    if not c.rolling then
        c.rolling = true
        SetEntityCoords(v, p.x, p.y, K.ground(p) + 0.2, false, false, false, false) SetEntityRotation(v, 0.0, 0.0, h, 2, true) SetVehicleOnGroundProperly(v)
        SetVehicleForwardSpeed(v, #(vector2(q.x - p.x, q.y - p.y)) / dt)
    end
    local e, u, r, w = GetEntityCoords(v), GetEntityVelocity(v), GetEntityRotation(v, 2), GetEntityRotationVelocity(v)
    SetEntityVelocity(v, (q.x - e.x) / dt, (q.y - e.y) / dt, math.min(u.z, 0.35)) -- never thrown up by something small on the road
    SetEntityAngularVelocity(v, w.x, w.y, math.rad(Curve.turned(r.z, g)) / dt)
    if c.o.steer then SetVehicleSteeringAngle(v, Curve.at(c.o.steer, t)[1]) end
    if c.o.brake then SetVehicleBrakeLights(v, t > c.o.brake) end
    c.now = { x = q.x, y = q.y, z = e.z + u.z * dt, h = g } -- where it will be in the picture that is drawn next
end
--- a point of a moving vehicle for the camera: right, ahead, up
function K.on(id, x, y, z) local c = cars[id] local n = c and c.now or c and (function() local e = GetEntityCoords(c.ent) return { x = e.x, y = e.y, z = e.z, h = GetEntityHeading(c.ent) } end)() if n then return Curve.place(n, x, y, z) end return K.place(0.0, 0.0) end

-- ---------------------------------------------------------------- light, weather, smoke
function K.lamp(x, y, z, colour, range, power) lamps[#lamps + 1] = { K.place(x, y, z), colour, (range or 8.0) + 0.0, (power or 2.0) + 0.0 } end
function K.nolamps() for i = #lamps, 1, -1 do lamps[i] = nil end end
--- o = { hour = 0..24, weather = 'EXTRASUNNY', rain = 0..1, crowd = 0..1, traffic = 0..1 }
function K.day(o) for k, v in pairs(o) do sky[k] = v end sky.new = true end
function K.asset(name) RequestNamedPtfxAsset(name) return until_(6, function() return HasNamedPtfxAssetLoaded(name) end) or note('no effects %s', name) end
--- an effect that goes on until the shot is over
function K.fx(asset, name, x, y, z, size)
    if not K.asset(asset) then return end
    local w = K.place(x, y) UseParticleFxAsset(asset)
    local f = StartParticleFxLoopedAtCoord(name, w.x, w.y, K.ground(w) + (z or 0.0), 0.0, 0.0, 0.0, (size or 1.0) + 0.0, false, false, false, false) fx[#fx + 1] = f return f
end
--- the heat vision of the game: warm bodies glow. Film a shot twice with the same camera, once with it, for the look "heat" of cut.py
function K.heat(on) SetSeethrough(on == true) end
--- a short effect at once. The asset has to be there already (k.asset in `set`)
function K.puff(asset, name, x, y, z, size) local w = K.place(x, y) UseParticleFxAsset(asset) StartParticleFxNonLoopedAtCoord(name, w.x, w.y, K.ground(w) + (z or 0.0), 0.0, 0.0, math.random() * 360.0, (size or 1.0) + 0.0, false, false, false) end
--- smoke from the driven wheels of a vehicle
function K.tyres(id, size)
    local c = cars[id] if not c or not K.asset('scr_recartheft') then return end
    for _, b in ipairs({ 'wheel_lr', 'wheel_rr' }) do UseParticleFxAsset('scr_recartheft') fx[#fx + 1] = StartParticleFxLoopedOnEntityBone('scr_wheel_burnout', c.ent, 0.0, -0.2, -0.25, 0.0, 0.0, 0.0, GetEntityBoneIndexByName(c.ent, b), (size or 0.5) + 0.0, false, false, false) end
end
--- a blast that is only seen and heard: no damage, and nothing happens on other players' screens beyond what the server lets through
--- People who play a clip flinch at any blast, whatever they were told; they are put back into it at once, so that they stay in their part.
function K.blast(x, y, z, kind)
    local w, was = K.place(x, y), {}
    for _, p in pairs(peds) do if p.calm and p.doing and DoesEntityExist(p.ent) then was[p] = GetEntityAnimCurrentTime(p.ent, p.doing[1], p.doing[2]) end end
    AddExplosion(w.x, w.y, K.ground(w) + (z or 0.5), kind or 7, 0.0, true, false, 0.0, true)
    CreateThread(function()
        local gone, again = 0.0, { 0.0, 0.06, 0.14, 0.25, 0.4 } -- in seconds of the world: some notice it later than others
        while again[1] do
            Wait(0) gone = gone + GetFrameTime()
            if gone >= again[1] then
                table.remove(again, 1)
                for p, at in pairs(was) do
                    local d = p.doing
                    if d and DoesEntityExist(p.ent) then
                        local long = GetAnimDuration(d[1], d[2])
                        ClearPedTasksImmediately(p.ent) TaskPlayAnim(p.ent, d[1], d[2], 1000.0, -8.0, -1, d[3], (at + gone / math.max(0.1, long)) % 1.0, false, false, false)
                    end
                end
            end
        end
    end)
end
function K.nofx()
    for _, f in ipairs(fx) do StopParticleFxLooped(f, false) RemoveParticleFx(f, false) end for i = #fx, 1, -1 do fx[i] = nil end
    local o = S.origin StopFireInRange(o.x, o.y, o.z, 80.0) RemoveParticleFxInRange(o.x, o.y, o.z, 80.0)
end
function K.words(id, o) local w = onGround(o.x, o.y) w.z = w.z + (o.z or 0.0) w.h = heading(o.turn) Words.put(id, o, w) end
function K.nowords() Words.clear() end

-- ---------------------------------------------------------------- once a picture, and the end
function S.frame(t)
    for _, c in pairs(cars) do if c.way then drive(c, t) end end
    for _, l in ipairs(lamps) do DrawLightWithRange(l[1].x, l[1].y, l[1].z, l[2][1], l[2][2], l[2][3], l[3], l[4]) end
    Words.frame()
end
--- the world: hour, weather, nobody in the street who was not put there
function S.world()
    HideHudAndRadarThisFrame() ThefeedHideThisFrame() DisableAllControlActions(0)
    local h = (sky.hour or 12.0) % 24.0 NetworkOverrideClockTime(math.floor(h), math.floor(h % 1.0 * 60.0), 0)
    if sky.new then sky.new = nil ClearOverrideWeather() SetOverrideWeather(sky.weather or 'EXTRASUNNY') SetWeatherTypeNowPersist(sky.weather or 'EXTRASUNNY') end
    SetRainLevel((sky.rain or -1.0) + 0.0)
    local c, v = (sky.crowd or 0.0) + 0.0, (sky.traffic or 0.0) + 0.0
    SetPedDensityMultiplierThisFrame(c) SetScenarioPedDensityMultiplierThisFrame(c, c) SetVehicleDensityMultiplierThisFrame(v) SetRandomVehicleDensityMultiplierThisFrame(v) SetParkedVehicleDensityMultiplierThisFrame(v)
end
--- before every shot: whoever does not belong to the film is taken away
function S.sweep()
    local o, mine = S.origin, { [PlayerPedId()] = true }
    for _, p in pairs(peds) do mine[p.ent] = true end for _, c in pairs(cars) do if c.driver then mine[c.driver] = true end end
    if (sky.crowd or 0.0) == 0.0 then for _, e in ipairs(GetGamePool('CPed')) do if not mine[e] and not IsPedAPlayer(e) and not NetworkGetEntityIsNetworked(e) then away(e) end end ClearAreaOfPeds(o.x, o.y, o.z, 60.0, 1) end
    if (sky.traffic or 0.0) == 0.0 then ClearAreaOfVehicles(o.x, o.y, o.z, 130.0, false, false, false, false, false) end
end
--- an empty set; a film calls it when it begins a new scene
function K.clear()
    for id in pairs(cars) do K.nocar(id) end for id in pairs(peds) do K.gone(id) end for id in pairs(props) do K.gone(id) end
    K.nofx() K.nolamps() K.heat(false) Words.clear()
end
function S.close()
    K.clear()
    for k in pairs(sky) do sky[k] = nil end
    NetworkClearClockTimeOverride() ClearOverrideWeather() ClearWeatherTypePersist() SetRainLevel(-1.0)
end
