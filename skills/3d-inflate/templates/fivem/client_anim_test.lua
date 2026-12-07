-- Test helper added by sollumz_export_animated.py --test-command. Remove it for production.
--   /animprop <model> <dict> <clip> [loop]   spawns the prop 1.5 m in front of you and plays a clip on it
--   /propclip <dict> <clip> [loop]           plays another clip on the last prop spawned with /animprop
--   /playanim <dict> <clip> [loop]           plays a clip on your own ped (for ped clip dictionaries)
--   /stopanim                                stops your ped's animation
--   /delanimprops                            deletes the props spawned with /animprop
-- The clip dictionary must be streamed as a BINARY .ycd (convert the .ycd.xml with CodeWalker first).

local spawned = {}

local function loadDict(dict)
    if not DoesAnimDictExist(dict) then
        print(('anim: dictionary %s does not exist (is %s.ycd binary and in stream/?)'):format(dict, dict))
        return false
    end
    RequestAnimDict(dict)
    local deadline = GetGameTimer() + 5000
    while not HasAnimDictLoaded(dict) and GetGameTimer() < deadline do Wait(0) end
    if not HasAnimDictLoaded(dict) then
        print(('anim: dictionary %s did not load'):format(dict))
        return false
    end
    return true
end

local function playOnProp(obj, dict, clip, loop)
    if not loadDict(dict) then return end
    -- PlayEntityAnim(entity, animName, animDict, blendDelta, loop, stayInAnim, delta, bitset, flags)
    PlayEntityAnim(obj, clip, dict, 8.0, loop, true, false, 0.0, 0)
    print(('anim: playing %s/%s on the prop'):format(dict, clip))
end

RegisterCommand('animprop', function(_, args)
    local name, dict, clip = args[1], args[2], args[3]
    if not (name and dict and clip) then
        print('usage: /animprop <model> <dict> <clip> [loop]')
        return
    end
    local model = joaat(name)
    if not IsModelInCdimage(model) then
        print(('animprop: model %s is not loaded (resource started? ytyp listed?)'):format(name))
        return
    end
    RequestModel(model)
    local deadline = GetGameTimer() + 5000
    while not HasModelLoaded(model) and GetGameTimer() < deadline do Wait(0) end
    if not HasModelLoaded(model) then
        print(('animprop: model %s did not load'):format(name))
        return
    end
    local ped = PlayerPedId()
    local pos = GetOffsetFromEntityInWorldCoords(ped, 0.0, 1.5, 0.0)
    local obj = CreateObject(model, pos.x, pos.y, pos.z, false, false, false)
    SetEntityHeading(obj, GetEntityHeading(ped))
    PlaceObjectOnGroundProperly(obj)
    FreezeEntityPosition(obj, true)
    SetModelAsNoLongerNeeded(model)
    spawned[#spawned + 1] = obj
    playOnProp(obj, dict, clip, args[4] == 'loop')
end, false)

RegisterCommand('propclip', function(_, args)
    local obj = spawned[#spawned]
    if not obj or not DoesEntityExist(obj) then
        print('propclip: spawn a prop with /animprop first')
        return
    end
    if not (args[1] and args[2]) then
        print('usage: /propclip <dict> <clip> [loop]')
        return
    end
    playOnProp(obj, args[1], args[2], args[3] == 'loop')
end, false)

RegisterCommand('playanim', function(_, args)
    local dict, clip = args[1], args[2]
    if not (dict and clip) then
        print('usage: /playanim <dict> <clip> [loop]')
        return
    end
    if not loadDict(dict) then return end
    -- flag 1 = loop, 0 = play once; 49 = loop + upper body + player can move
    local flag = args[3] == 'loop' and 1 or 0
    TaskPlayAnim(PlayerPedId(), dict, clip, 8.0, -8.0, -1, flag, 0.0, false, false, false)
    print(('anim: playing %s/%s on your ped'):format(dict, clip))
end, false)

RegisterCommand('stopanim', function()
    ClearPedTasks(PlayerPedId())
end, false)

RegisterCommand('delanimprops', function()
    for _, obj in ipairs(spawned) do
        if DoesEntityExist(obj) then DeleteObject(obj) end
    end
    spawned = {}
end, false)
