-- Words that stand in the world: a small page drawn as a texture on an upright plane, hidden by what stands before it.
Words = {}
local all, serial = {}, 0
local WIDE, HIGH = 2048, 512

--- k.words(id, { text, x, y, z, size = height of the letters in metres, colour, glow = 0..2, glowColour, font, turn })
function Words.put(id, o, place)
    if all[id] then Words.drop(id) end
    serial = serial + 1
    local m = { txd = 'cinekit_words_' .. serial, o = o, at = place, from = GetNetworkTime() }
    m.dui = CreateDui(('https://cfx-nui-%s/html/words.html'):format(GetCurrentResourceName()), WIDE, HIGH)
    CreateRuntimeTextureFromDuiHandle(CreateRuntimeTxd(m.txd), 'page', GetDuiHandle(m.dui))
    all[id] = m
    CreateThread(function()
        while m.dui and not IsDuiAvailable(m.dui) and GetNetworkTime() - m.from < 8000 do Wait(0) end
        Wait(500)
        if m.dui then
            SendDuiMessage(m.dui, json.encode({ text = o.text, font = o.font, colour = o.colour, glow = o.glow, glowColour = o.glowColour }))
            Wait(300) m.ready = true
        end
    end)
end
function Words.ready() for _, m in pairs(all) do if not m.ready and GetNetworkTime() - m.from < 9000 then return false end end return true end
function Words.drop(id) local m = all[id] if m then if m.dui then DestroyDui(m.dui) m.dui = nil end all[id] = nil end end
function Words.clear() for id in pairs(all) do Words.drop(id) end end

function Words.frame()
    for _, m in pairs(all) do
        if m.ready then
            local a, high = m.at, (m.o.size or 1.0) * 2.0 -- the letters fill half of the page
            local wide, r = high * WIDE / HIGH, math.rad(a.h)
            local rx, ry = math.cos(r) * wide * 0.5, math.sin(r) * wide * 0.5
            local low, top = a.z - high * 0.25, a.z + high * 0.75
            local lx, ly, qx, qy = a.x - rx, a.y - ry, a.x + rx, a.y + ry
            DrawSpritePoly(qx, qy, low, qx, qy, top, lx, ly, top, 255, 255, 255, 255, m.txd, 'page', 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0)
            DrawSpritePoly(lx, ly, top, lx, ly, low, qx, qy, low, 255, 255, 255, 255, m.txd, 'page', 0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0)
        end
    end
end
