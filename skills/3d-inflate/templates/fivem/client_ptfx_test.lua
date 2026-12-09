-- Test helper added by fivem_ptfx_resource.py --test-command. Remove it for production.
--   /ptfx <dict> <effect> [scale]   start a looped effect 1.5 m in front of you (any dictionary)
--   /ptfx_once <dict> <effect> [scale]  play a one-shot effect there instead
--   /ptfx_hand <dict> <effect> [scale]  looped effect on your right hand (ped bone 57005)
--   /ptfx_stop                      stop the effects started with these commands
--   /ptfx_list                      print the attachments from config.lua
--   /ptfx_debug                     (client_ptfx.lua) markers at every active attach point

local res = GetCurrentResourceName()
local started = {}

local function args3(args)
    local dict, effect = args[1], args[2]
    if not dict or not effect then
        print('usage: /ptfx <dict> <effect> [scale]   (dict = .ypt name, effect = ParticleEffectRule name)')
        return nil
    end
    return dict, effect, tonumber(args[3] or '1.0') + 0.0
end

RegisterCommand('ptfx', function(_, args)
    local dict, effect, scale = args3(args)
    if not dict then return end
    local ped = PlayerPedId()
    local h = exports[res]:StartOnEntity(dict, effect, ped, { offset = { 0.0, 1.5, 0.0 }, scale = scale })
    if h then
        started[#started + 1] = h
        print(('[ptfx] started %s/%s (handle %d)'):format(dict, effect, h))
    else
        print(('[ptfx] %s/%s did not start: wrong name, or a one-shot effect (try /ptfx_once)'):format(dict, effect))
    end
end, false)

RegisterCommand('ptfx_once', function(_, args)
    local dict, effect, scale = args3(args)
    if not dict then return end
    local pos = GetOffsetFromEntityInWorldCoords(PlayerPedId(), 0.0, 1.5, 0.0)
    local ok = exports[res]:PlayAtCoord(dict, effect, pos, { scale = scale })
    print(('[ptfx] one-shot %s/%s: %s'):format(dict, effect, ok and 'played' or 'failed'))
end, false)

RegisterCommand('ptfx_hand', function(_, args)
    local dict, effect, scale = args3(args)
    if not dict then return end
    local h = exports[res]:StartOnEntity(dict, effect, PlayerPedId(), { ped_bone = 57005, scale = scale })
    if h then started[#started + 1] = h end
    print(('[ptfx] hand %s/%s: %s'):format(dict, effect, h and 'started' or 'failed'))
end, false)

RegisterCommand('ptfx_stop', function()
    for _, h in ipairs(started) do exports[res]:Stop(h) end
    print(('[ptfx] stopped %d effect(s)'):format(#started))
    started = {}
end, false)

RegisterCommand('ptfx_list', function()
    for i, a in ipairs(Config.Attachments) do
        print(('[ptfx] %d: %s %s -> %s/%s%s%s'):format(i, a.target, a.model, a.dict, a.effect,
            a.bone and (' bone ' .. a.bone) or '', a.ped_bone and (' ped bone ' .. a.ped_bone) or ''))
    end
end, false)
