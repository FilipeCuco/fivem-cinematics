-- moves a car along a curve for my cinematic
local path = { { 0.0, 0.0, 0.0 }, { 10.0, 30.0, -20.0 }, { 40.0, 50.0, -70.0 } } -- x, y, heading, one second apart

RegisterCommand('drive', function()
    local model = `sultan`
    RequestModel(model) while not HasModelLoaded(model) do Wait(0) end
    local base = GetEntityCoords(PlayerPedId())
    local car = CreateVehicle(model, base.x, base.y, base.z, 0.0, false, false)
    FreezeEntityPosition(car, true)
    local t0 = GetGameTimer()
    while true do
        local t = (GetGameTimer() - t0) / 1000
        local i = math.floor(t) + 1
        if i >= #path then break end
        local a, b, f = path[i], path[i + 1], t % 1
        local x, y, h = a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f
        SetEntityCoordsNoOffset(car, base.x + x, base.y + y, base.z - 0.4, true, true, true)
        SetEntityRotation(car, 0.0, 7.0, h, 2, true) -- lean into the curve
        Wait(0)
    end
    DeleteEntity(car)
end)
