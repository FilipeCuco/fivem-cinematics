-- Reads a film from films/ every time it is played (no restart after a change), sends it to the player who films, writes down what was filmed.
-- /cine <film> [shot,shot] [slow]     /cine stop          needs the permission  command.cine
-- With `set cinekit_files true` in server.cfg the same can be asked for by a file (request.json), so that a script can film while the game is in the
-- background. Only for a development server: whoever can write into this folder can then start films.
local ME = GetCurrentResourceName()
local waiting = {}

local function tell(src, text) if src and src > 0 then TriggerClientEvent('chat:addMessage', src, { args = { 'cinekit', text } }) end print('cinekit: ' .. text) end
local function result(id, data) SaveResourceFile(ME, 'out/last.json', json.encode({ id = id, at = os.time(), result = data }), -1) end

local function play(src, id, film, only, slow)
    film = tostring(film or '')
    if not film:match('^[%w_%-]+$') then return false, 'which film? a name from films/ without .lua' end -- never a path
    local code = LoadResourceFile(ME, 'films/' .. film .. '.lua')
    if not code then return false, 'there is no films/' .. film .. '.lua' end
    local set
    if type(only) == 'string' and only ~= '' and only ~= 'all' then set = {} for n in only:gmatch('[^,%s]+') do set[n] = true end end
    slow = tonumber(slow) if slow and (slow < 1 or slow > 32) then return false, 'slow goes from 1 to 32' end
    waiting[src] = id
    TriggerClientEvent('cinekit:film', src, id, film, code, set, slow)
    return true
end

RegisterCommand('cine', function(src, args)
    if src == 0 then return tell(0, 'to be used in the game') end
    if args[1] == 'stop' then return TriggerClientEvent('cinekit:stop', src) end
    local ok, err = play(src, 'chat', args[1], args[2], args[3])
    if not ok then tell(src, err) end
end, true) -- true: only with the permission

RegisterNetEvent('cinekit:done', function(id, data)
    local src = source
    if waiting[src] ~= id or type(data) ~= 'table' then return end -- only an answer to what was asked
    waiting[src] = nil
    result(id, data)
    tell(src, ('%s: %d shots%s'):format(tostring(data.film), #(data.shots or {}), #(data.notes or {}) > 0 and ', ' .. #data.notes .. ' notes, see out/last.json' or ''))
end)
AddEventHandler('playerDropped', function() waiting[source] = nil end)

if GetConvar('cinekit_files', 'false') == 'true' then
    CreateThread(function()
        local seen = LoadResourceFile(ME, 'out/request.json') -- what lies there from the last time is old
        while true do
            Wait(400)
            local text = LoadResourceFile(ME, 'out/request.json')
            if text and text ~= seen then
                local ok, q = pcall(json.decode, text)
                if ok and type(q) == 'table' and q.id then
                    seen = text
                    local who = tonumber(q.player)
                    if not who then for _, p in ipairs(GetPlayers()) do if IsPlayerAceAllowed(p, 'command.cine') then who = tonumber(p) break end end end
                    if not who or not GetPlayerName(who) or not IsPlayerAceAllowed(who, 'command.cine') then result(q.id, { shots = {}, notes = { 'nobody in the game has the permission command.cine' } })
                    elseif q.stop then TriggerClientEvent('cinekit:stop', who)
                    else local good, err = play(who, q.id, q.film, q.shots, q.slow) if not good then result(q.id, { shots = {}, notes = { err } }) end end
                end
            end
        end
    end)
end
