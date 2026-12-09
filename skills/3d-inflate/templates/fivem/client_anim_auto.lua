-- Added by sollumz_export_animated.py --autoplay. Plays a looping clip on every copy of the prop near
-- the player: props spawned by any script, placed in a map (ymap) or streamed in later. Each copy
-- starts at a random point of the loop, so rows of the same prop do not move in step.
-- The clip dictionary must be streamed as a BINARY .ycd (convert the .ycd.xml with CodeWalker first).

local AutoAnim = {
{{ROWS}}
}
local RANGE = 150.0     -- metres from the player
local SCAN_MS = 1000

local byModel = {}
for _, row in ipairs(AutoAnim) do
    byModel[joaat(row.model)] = row
end

local function loadDict(dict)
    if not DoesAnimDictExist(dict) then
        return false
    end
    RequestAnimDict(dict)
    local deadline = GetGameTimer() + 3000
    while not HasAnimDictLoaded(dict) and GetGameTimer() < deadline do Wait(0) end
    return HasAnimDictLoaded(dict)
end

local warned = {}
local playing = {}

CreateThread(function()
    while true do
        local me = GetEntityCoords(PlayerPedId())
        local seen = {}
        for _, obj in ipairs(GetGamePool('CObject')) do
            local row = byModel[GetEntityModel(obj)]
            if row and #(GetEntityCoords(obj) - me) < RANGE then
                seen[obj] = true
                if not playing[obj] then
                    if loadDict(row.dict) then
                        PlayEntityAnim(obj, row.clip, row.dict, 8.0, true, true, false, 0.0, 0)
                        SetEntityAnimCurrentTime(obj, row.dict, row.clip, math.random())
                        playing[obj] = true
                    elseif not warned[row.dict] then
                        warned[row.dict] = true
                        print(('autoplay: clip dictionary %s did not load (is %s.ycd binary and in stream/?)')
                            :format(row.dict, row.dict))
                    end
                end
            end
        end
        for obj in pairs(playing) do
            if not seen[obj] then playing[obj] = nil end
        end
        Wait(SCAN_MS)
    end
end)
