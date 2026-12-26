-- An example: somebody waits at a corner by night, a car comes for him. Five shots, 12 beats at 120 bpm = 6 seconds.
-- Play it with  /cine example   or rehearse it at normal speed with  /cine example all 1
--
-- Before the shots, write down who stands where and why. Nobody is there only to fill the picture:
--   waiter   waits for the car, looks at his phone, looks up when he hears it
--   smoker   works in the shop, has a break at the door
--   a, b     friends who talk on the left pavement
--   taxi     waits at the lights
local ORIGIN = { x = -57.43, y = -92.494, z = 56.751, h = 293.9 } -- a street corner with a shop in Hawick; x to the right, y towards the shop

-- the way of the car: { second, x, y, turn }. Down its own lane, sideways round the end, to a stop at the kerb
local WAY = { { 0.0, 38.0, 25.5, 138.0 }, { 0.75, 26.0, 12.2, 138.0 }, { 1.49, 14.0, -1.1, 137.0 }, { 2.02, 7.9, -6.7, 112.0 }, { 2.45, 4.5, -8.5, 82.0 }, { 2.9, 3.3, -8.8, 93.0 }, { 3.4, 3.2, -8.8, 95.0 }, { 6.0, 3.2, -8.8, 95.0 } }
local STEER = { { 0.0, 0.0 }, { 1.45, 0.0 }, { 1.8, 30.0 }, { 2.4, 22.0 }, { 3.0, 0.0 } }

--- everybody on their marks; called by every shot, so that all shots show the same evening
local function evening(k)
    k.day({ hour = 22.6, weather = 'RAIN', rain = 0.1 })
    k.nofx() k.nolamps()
    k.lamp(-1.9, -1.6, 2.6, { 255, 70, 170 }, 6, 1.3) k.lamp(0.3, -1.9, 2.6, { 255, 214, 170 }, 5, 1.7) k.lamp(-6.0, -5.2, 3.6, { 90, 150, 255 }, 13, 2.2) k.lamp(2.6, -6.0, 3.4, { 150, 190, 255 }, 9, 1.4)
    k.ped('waiter', 'a_m_y_business_02', 0.9, -4.2, 190.0, { clip = 'text' })
    k.ped('smoker', 'mp_m_shopkeep_01', -3.4, -1.4, 205.0, { clip = 'smoke' })
    k.ped('a', 'a_m_y_hipster_01', -7.2, -1.0, 236.0, { clip = 'listen' }) k.ped('b', 'a_f_y_hipster_02', -6.2, -1.7, 56.0, { clip = 'listen' })
    k.car('taxi', 'taxi', { x = -17.6, y = -7.2, turn = 301.0, lights = 'low' }) k.driver('taxi', 'a_m_m_eastsa_01')
    k.car('car', 'kuruma', { colour = { 9, 9, 11 }, neon = { 255, 0, 80 }, plate = 'CINEKIT' })
end
local function coming(k) evening(k) k.way('car', WAY, { steer = STEER, brake = 1.5, rest = true }) end

return {
    fps = 60,          -- of the recording
    bpm = 120,         -- of the music; the length of a shot is given in beats
    handles = 0.22,    -- seconds filmed more than needed, for the cut
    origin = ORIGIN,
    player = { -15.5, 8.0, 1.0 }, -- where the player waits unseen: near, on solid ground, out of every picture
    order = { 'headlights', 'beside', 'stop', 'eyes', 'name' },
    shots = {
        -- headlights out of the dark, past the lens. Fast, so 12 recorded pictures for every picture of the film
        headlights = { beats = 2, slow = 12, warm = 0.6, from = 0.52, hand = 0.5, jolt = { 0.86, 1.6 }, set = coming,
            cam = { { 0.0, 13.0, -3.6, 0.42, 24.0, 10.0, 0.9, 50.0, -3.0 }, { 0.7, 13.0, -3.6, 0.42, 22.0, 7.8, 0.9, 53.0, -3.0 }, { 1.3, 13.0, -3.6, 0.42, 16.0, 1.0, 0.8, 60.0, -5.0 } } },
        -- on the side of the car
        beside = { beats = 2, slow = 8, warm = 0.55, from = 0.72, hand = 0.55, set = coming,
            see = function(k) return k.on('car', 1.45, -1.15, 0.28), k.on('car', 0.72, 4.0, 0.22), 72.0, 2.0 end },
        -- over his shoulder: it slides to a stop, he looks up
        stop = { beats = 2, slow = 8, warm = 0.5, from = 1.72, hand = 0.9, jolt = { 0.7, 0.8 },
            set = function(k) coming(k) k.tyres('car', 0.45) end,
            at = { { 0.3, function(k) k.look('waiter', 3.2, -8.8) k.look('smoker', 3.2, -8.8) end } },
            cam = { { 0.0, -1.7, -3.0, 1.55, 2.2, -6.0, 1.15, 56.0, -3.0 }, { 1.3, -1.9, -3.3, 1.5, 1.8, -6.4, 1.15, 52.0, 0.0 } } },
        -- he puts the phone away; the car stands behind the lens now
        eyes = { beats = 2, warm = 0.4, hand = 0.5, depth = 0.8,
            set = function(k) evening(k) k.ped('waiter', 'a_m_y_business_02', 0.9, -4.2, 200.0, { clip = 'look' }) k.look('waiter', 3.2, -8.8, 1.2) k.park('car', 3.2, -8.8, 95.0) k.driver('car') end,
            cam = { { 0.0, 1.9, -5.9, 1.45, 0.9, -4.2, 1.6, 42.0, 2.0 }, { 1.2, 1.6, -5.5, 1.5, 0.9, -4.2, 1.62, 38.0, 0.0 } } },
        -- the name stands in the street
        name = { beats = 4, slow = 4, warm = 0.8, hand = 0.5,
            set = function(k)
                evening(k) k.gone('waiter') k.park('car', 3.2, -8.8, 95.0) k.driver('car')
                k.lamp(0.6, -4.4, 0.9, { 255, 30, 110 }, 6, 3.5)
                k.words('title', { text = 'YOUR NAME', x = -0.4, y = -4.0, z = 1.3, size = 1.3, glow = 1, glowColour = '#ff2d7a' })
            end,
            cam = { { 0.0, -3.2, -8.0, 0.6, 0.2, -3.0, 1.7, 70.0, 6.0 }, { 0.5, -2.6, -11.6, 0.6, 0.4, -3.5, 1.7, 60.0, 1.0 }, { 2.3, -1.2, -12.2, 0.55, 0.5, -3.5, 1.75, 58.0, -1.0 } } },
    },
}
