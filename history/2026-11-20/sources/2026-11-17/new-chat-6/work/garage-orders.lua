local Orders = {}

function Orders.new()
    return { phase = "available", owner = nil, bolts = {}, balances = {} }
end

function Orders.balance(state, user)
    return state.balances[user] or 100
end

function Orders.reset(state)
    state.phase = "available"
    state.owner = nil
    state.bolts = {}
end

function Orders.act(state, user, action, bolt)
    local phase = state.phase
    if phase == "available" and action == "accept" then
        state.owner = user
        state.phase = "diagnose"
        return true
    end
    if state.owner ~= user then
        return false
    end
    if phase == "diagnose" and action == "scan" then
        state.phase = "raise"
    elseif phase == "raise" and action == "raise" then
        state.phase = "loosen"
    elseif (phase == "loosen" or phase == "tighten") and action == "bolt" then
        if type(bolt) ~= "number" or bolt % 1 ~= 0 or bolt < 1 or bolt > 4 then
            return false
        end
        if state.bolts[bolt] then
            return false
        end
        state.bolts[bolt] = true
        if state.bolts[1] and state.bolts[2] and state.bolts[3] and state.bolts[4] then
            state.phase = phase == "loosen" and "removeWheel" or "lower"
            state.bolts = {}
        end
    elseif phase == "removeWheel" and action == "wheel" then
        state.phase = "removePart"
    elseif phase == "removePart" and action == "part" then
        state.phase = "buy"
    elseif phase == "buy" and action == "buy" then
        state.balances[user] = Orders.balance(state, user) - 35
        state.phase = "installPart"
    elseif phase == "installPart" and action == "part" then
        state.phase = "installWheel"
    elseif phase == "installWheel" and action == "wheel" then
        state.phase = "tighten"
    elseif phase == "lower" and action == "lower" then
        state.phase = "finish"
    elseif phase == "finish" and action == "finish" then
        state.balances[user] = Orders.balance(state, user) + 120
        Orders.reset(state)
    else
        return false
    end
    return true
end

return Orders
