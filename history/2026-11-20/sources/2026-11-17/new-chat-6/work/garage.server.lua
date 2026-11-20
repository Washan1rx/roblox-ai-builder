local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Orders = require(script.Parent:WaitForChild("Orders"))

local garage = workspace:WaitForChild("MotorBay")
local moving = garage:WaitForChild("LiftAssembly")
local startPivot = moving:GetPivot()
local wheel = moving:WaitForChild("ServiceWheel")
local bolts = moving:WaitForChild("Bolts")
local shock = moving:WaitForChild("Shock")
local state = Orders.new()
local movingLift = false
local currentTween
local promptRecords = {}
local displays = {}

local steps = {
    available = {"01  /  JOB BOARD", "Accept the repair order at the front desk."},
    diagnose = {"02  /  DIAGNOSIS", "Use the diagnostic cart to investigate the front-left knock."},
    raise = {"03  /  LIFT", "Front-left shock absorber is worn. Raise the lift."},
    loosen = {"04  /  REMOVE WHEEL", "Undo all four wheel bolts individually."},
    removeWheel = {"04  /  REMOVE WHEEL", "Pull off the front-left wheel."},
    removePart = {"05  /  SUSPENSION", "Remove the worn shock absorber behind the wheel."},
    buy = {"06  /  PARTS COUNTER", "Order a replacement shock absorber for $35."},
    installPart = {"07  /  REASSEMBLY", "Fit the new shock absorber in the wheel well."},
    installWheel = {"07  /  REASSEMBLY", "Refit the wheel."},
    tighten = {"07  /  REASSEMBLY", "Tighten all four bolts individually."},
    lower = {"08  /  FINAL CHECK", "Lower the car at the lift controls."},
    finish = {"08  /  FINAL CHECK", "Close the job at the front desk and collect $120."},
}

local function text(parent, name, position, size, value, color, textSize, bold)
    local label = Instance.new("TextLabel")
    label.Name = name
    label.BackgroundTransparency = 1
    label.Position = position
    label.Size = size
    label.Text = value
    label.TextColor3 = color
    label.TextSize = textSize
    label.Font = bold and Enum.Font.GothamBold or Enum.Font.GothamMedium
    label.TextXAlignment = Enum.TextXAlignment.Left
    label.Parent = parent
    return label
end

local function update()
    for player, display in pairs(displays) do
        local step = steps[state.phase]
        display.stage.Text = step[1]
        display.task.Text = state.owner and state.owner ~= player.UserId
            and "This bay is occupied. The next order opens after checkout." or step[2]
        display.cash.Text = ("$%d"):format(Orders.balance(state, player.UserId))
        local count = 0
        for _ in pairs(state.bolts) do count += 1 end
        local boltPhase = state.phase == "loosen" or state.phase == "tighten"
        display.status.Text = movingLift and "LIFT IN MOTION"
            or boltPhase and ("%d / 4 BOLTS"):format(count)
            or state.phase == "installPart" and "INVENTORY: NEW SHOCK ×1"
            or "APPROACH A STATION  ·  E / TAP"
    end
    for _, record in ipairs(promptRecords) do
        record.prompt.Enabled = not movingLift and record.phase == state.phase
            and (not record.bolt or not state.bolts[record.bolt])
    end
end

local function displayPart(container, visible)
    for _, part in ipairs(container:GetDescendants()) do
        if part:IsA("BasePart") then part.Transparency = visible and 0 or 1 end
    end
end

local function applyVisuals()
    local phase = state.phase
    local removed = phase == "removePart" or phase == "buy" or phase == "installPart" or phase == "installWheel"
    displayPart(wheel, not removed)
    local boltCount = 0
    for i = 1, 4 do
        local part = bolts:FindFirstChild("Bolt" .. i)
        local visible = not removed and phase ~= "removeWheel"
        if phase == "loosen" then visible = not state.bolts[i] end
        if phase == "tighten" then visible = state.bolts[i] == true end
        part.Transparency = visible and 0 or 1
        if visible then boltCount += 1 end
    end
    shock.Transparency = (phase == "buy" or phase == "installPart") and 1 or 0
    local replaced = phase == "installWheel" or phase == "tighten" or phase == "lower" or phase == "finish"
    shock.Color = replaced and Color3.fromRGB(65, 217, 188) or Color3.fromRGB(174, 87, 53)
    garage:SetAttribute("Stage", phase)
    garage:SetAttribute("VisibleBolts", boltCount)
end

local function animateLift(raising)
    movingLift = true
    local driver = Instance.new("CFrameValue")
    driver.Value = moving:GetPivot()
    local connection = driver:GetPropertyChangedSignal("Value"):Connect(function()
        moving:PivotTo(driver.Value)
    end)
    local goal = startPivot + Vector3.new(0, raising and 2.65 or 0, 0)
    local tween = TweenService:Create(driver, TweenInfo.new(2.1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), {Value = goal})
    currentTween = tween
    tween.Completed:Once(function(result)
        connection:Disconnect()
        driver:Destroy()
        if currentTween ~= tween then return end
        currentTween = nil
        movingLift = false
        if result == Enum.PlaybackState.Completed then moving:PivotTo(goal) end
        update()
    end)
    tween:Play()
end

local function addPrompt(part, phase, action, label, object, bolt)
    local prompt = Instance.new("ProximityPrompt")
    prompt.Name = phase .. (bolt and tostring(bolt) or "")
    prompt.ActionText = label
    prompt.ObjectText = object
    prompt.HoldDuration = bolt and 0.35 or 0.28
    prompt.MaxActivationDistance = bolt and 4.7 or 8
    prompt.RequiresLineOfSight = false
    prompt.ClickablePrompt = true
    if bolt then
        prompt.UIOffset = Vector2.new((bolt % 2 == 0 and 1 or -1) * 58, (bolt > 2 and 1 or -1) * 44)
        prompt.KeyboardKeyCode = ({Enum.KeyCode.E, Enum.KeyCode.R, Enum.KeyCode.F, Enum.KeyCode.T})[bolt]
        prompt.GamepadKeyCode = ({Enum.KeyCode.ButtonX, Enum.KeyCode.ButtonY,
            Enum.KeyCode.ButtonB, Enum.KeyCode.ButtonA})[bolt]
    end
    prompt.Parent = part
    table.insert(promptRecords, {prompt = prompt, phase = phase, bolt = bolt})
    prompt.Triggered:Connect(function(player)
        local character = player.Character
        local root = character and character:FindFirstChild("HumanoidRootPart")
        local humanoid = character and character:FindFirstChildOfClass("Humanoid")
        if not prompt.Enabled or not root or not humanoid or humanoid.Health <= 0
            or (root.Position - part.Position).Magnitude > prompt.MaxActivationDistance + 1.25 then return end
        if not Orders.act(state, player.UserId, action, bolt) then return end
        if action == "raise" or action == "lower" then animateLift(action == "raise") end
        if action == "finish" then
            local display = displays[player]
            if display then
                display.receipt.Text = "ORDER CLOSED  ·  $120 PAYOUT  ·  $85 NET"
                task.delay(5, function()
                    if display.receipt.Parent then display.receipt.Text = "" end
                end)
            end
        end
        applyVisuals()
        update()
    end)
end

local stations = garage:WaitForChild("Stations")
addPrompt(stations.Desk, "available", "accept", "Accept order", "MB-01 • Front-left knock")
addPrompt(stations.Desk, "finish", "finish", "Close job · +$120", "Front desk")
addPrompt(stations.Diagnostics, "diagnose", "scan", "Run inspection", "Diagnostic cart")
addPrompt(stations.Controls, "raise", "raise", "Raise lift", "Lift controls")
addPrompt(stations.Controls, "lower", "lower", "Lower lift", "Lift controls")
addPrompt(stations.Parts, "buy", "buy", "Order shock · $35", "Parts counter")
addPrompt(moving.WheelPoint, "removeWheel", "wheel", "Remove wheel", "Front-left wheel")
addPrompt(moving.WheelPoint, "installWheel", "wheel", "Refit wheel", "Front-left wheel")
addPrompt(moving.ShockPoint, "removePart", "part", "Remove worn shock", "Wheel well")
addPrompt(moving.ShockPoint, "installPart", "part", "Fit new shock", "Wheel well")
for i = 1, 4 do
    local bolt = bolts:FindFirstChild("Bolt" .. i)
    addPrompt(bolt, "loosen", "bolt", "Loosen", "Bolt " .. i, i)
    addPrompt(bolt, "tighten", "bolt", "Tighten", "Bolt " .. i, i)
end

local function sign(part, caption, subtitle)
    local gui = Instance.new("SurfaceGui")
    gui.Face = Enum.NormalId.Front
    gui.CanvasSize = Vector2.new(760, 180)
    gui.LightInfluence = 0
    gui.Parent = part
    text(gui, "Title", UDim2.fromOffset(38, 29), UDim2.fromOffset(680, 68),
        caption, Color3.fromRGB(238, 243, 249), 54, true)
    text(gui, "Subtitle", UDim2.fromOffset(40, 105), UDim2.fromOffset(680, 44),
        subtitle, Color3.fromRGB(85, 218, 192), 22, true)
end

sign(garage.Signs.Brand, "MOTOR BAY", "INDEPENDENT AUTO WORKSHOP")
sign(garage.Signs.Reception, "RECEPTION", "SERVICE ORDERS   /   CHECKOUT")
sign(garage.Signs.Supply, "PARTS", "COMPONENTS   /   INVENTORY")

local function setupPlayer(player)
    local playerGui = player:WaitForChild("PlayerGui")
    local gui = Instance.new("ScreenGui")
    gui.Name = "MotorBayWorkOrder"
    gui.ResetOnSpawn = false
    gui.Parent = playerGui
    local panel = Instance.new("Frame")
    panel.Size = UDim2.new(0.92, 0, 0, 155)
    panel.Position = UDim2.fromOffset(18, 18)
    panel.BackgroundColor3 = Color3.fromRGB(20, 29, 39)
    panel.BorderSizePixel = 0
    panel.Parent = gui
    local cap = Instance.new("UISizeConstraint")
    cap.MaxSize = Vector2.new(420, 155)
    cap.Parent = panel
    local corners = Instance.new("UICorner")
    corners.CornerRadius = UDim.new(0, 12)
    corners.Parent = panel
    local mint = Color3.fromRGB(85, 218, 192)
    local white = Color3.fromRGB(243, 247, 250)
    local stage = text(panel, "Stage", UDim2.fromOffset(15, 35), UDim2.new(1,-30,0,22), "", mint, 14, true)
    local taskLabel = text(panel, "Task", UDim2.fromOffset(15,61), UDim2.new(1,-30,0,52), "", white, 16, false)
    taskLabel.TextWrapped = true
    local status = text(panel, "Status", UDim2.fromOffset(15, 123), UDim2.new(1,-30,0,19), "", mint, 12, true)
    text(panel, "Brand", UDim2.fromOffset(15, 9), UDim2.new(1,-30,0,25), "MOTOR BAY / WORK ORDER", white, 14, true)
    local cash = text(panel, "Cash", UDim2.new(1,-79,0,9), UDim2.fromOffset(66,23), "", mint, 16, true)
    cash.TextXAlignment = Enum.TextXAlignment.Right
    local receipt = text(gui, "Receipt", UDim2.fromOffset(20,181), UDim2.new(0.92,0,0,24), "", mint, 14, true)
    receipt.TextStrokeTransparency = 0.4
    displays[player] = {stage = stage, task = taskLabel, cash = cash, status = status, receipt = receipt}
    update()
end

Players.PlayerAdded:Connect(setupPlayer)
Players.PlayerRemoving:Connect(function(player)
    displays[player] = nil
    state.balances[player.UserId] = nil
    if state.owner == player.UserId then
        if currentTween then
            local tween = currentTween
            currentTween = nil
            tween:Cancel()
        end
        movingLift = false
        moving:PivotTo(startPivot)
        Orders.reset(state)
        applyVisuals()
        update()
    end
end)
for _, player in ipairs(Players:GetPlayers()) do task.spawn(setupPlayer, player) end
applyVisuals()
update()
