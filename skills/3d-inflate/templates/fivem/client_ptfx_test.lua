-- Test helper added by fivem_ptfx_resource.py --test-command. Remove it for production.
--   /ptfx <dict> <effect> [scale]   start a looped effect 1.5 m in front of you (any dictionary)
--   /ptfx_once <dict> <effect> [scale]  play a one-shot effect there instead
--   /ptfx_hand <dict> <effect> [scale]  looped effect on your right hand (ped bone 57005)
--   /ptfx_stop                      stop the effects started with these commands
--   /ptfx_list                      print the attachments from config.lua (with their numbers)
--   /ptfx_set <n> <effect|dict/effect> [scale]  swap attachment n's effect live, to try effects in place
--                                   (lasts until the resource restarts; copy the winner into config.lua)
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
        print(('[ptfx] %d: %s %s -> %s/%s scale %s%s%s'):format(i, a.target, a.model, a.dict, a.effect,
            tostring(a.scale or 1.0), a.bone and (' bone ' .. a.bone) or '',
            a.ped_bone and (' ped bone ' .. a.ped_bone) or ''))
    end
end, false)

RegisterCommand('ptfx_set', function(_, args)
    local i, fx = tonumber(args[1] or ''), args[2]
    local a = i and Config.Attachments[i]
    if not a or not fx then
        print('usage: /ptfx_set <n from /ptfx_list> <effect or dict/effect> [scale]')
        return
    end
    local d, e = fx:match('^([^/]+)/(.+)$')
    if d then a.dict, a.effect = d, e else a.effect = fx end
    if args[3] then a.scale = (tonumber(args[3]) or a.scale) + 0.0 end
    exports[res]:RestartAll()
    print(('[ptfx] %d now %s/%s scale %s (live only: put it in config.lua to keep it)'):format(i, a.dict, a.effect,
        tostring(a.scale)))
end, false)
