-- Test helper added by sollumz_export_ydr.py --test-command. Remove it for production.
--   /spawnprop <model>   places the prop 1.5 m in front of you, on the ground
--   /delprops            deletes the props spawned with /spawnprop

local spawned = {}

RegisterCommand('spawnprop', function(_, args)
    local name = args[1]
    if not name then
        print('usage: /spawnprop <model>')
        return
    end
    local model = joaat(name)
    if not IsModelInCdimage(model) then
        print(('spawnprop: model %s is not loaded (check the resource is started and the ytyp is listed)'):format(name))
        return
    end
    RequestModel(model)
    local deadline = GetGameTimer() + 5000
    while not HasModelLoaded(model) and GetGameTimer() < deadline do Wait(0) end
    if not HasModelLoaded(model) then
        print(('spawnprop: model %s did not load'):format(name))
        return
    end
    local ped = PlayerPedId()
    local pos = GetOffsetFromEntityInWorldCoords(ped, 0.0, 1.5, 0.0)
    local obj = CreateObject(model, pos.x, pos.y, pos.z, false, false, false)
    -- the prop's front is its local -Y; with the ped's heading, -Y points back at the player
    SetEntityHeading(obj, GetEntityHeading(ped))
    PlaceObjectOnGroundProperly(obj)
    FreezeEntityPosition(obj, true)
    SetModelAsNoLongerNeeded(model)
    spawned[#spawned + 1] = obj
    print(('spawnprop: %s spawned'):format(name))
end, false)

RegisterCommand('delprops', function()
    for _, obj in ipairs(spawned) do
        if DoesEntityExist(obj) then DeleteObject(obj) end
    end
    spawned = {}
end, false)
