local Players = game:GetService("Players")
local Input = game:GetService("UserInputService")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local garage = workspace:WaitForChild("MotorBay")
local lift = garage:WaitForChild("LiftAssembly")
local wheelPoint = lift:WaitForChild("WheelPoint")

local serviceTargets = {
    loosen = lift.ServiceWheel,
    removeWheel = lift.ServiceWheel,
    removePart = lift.Shock,
    installPart = lift.ShockPoint,
    installWheel = lift.WheelPoint,
    tighten = lift.ServiceWheel,
}
local fov = 110
local active = false
local loweredHumanoid
local savedOffset

local gui = Instance.new("ScreenGui")
gui.Name = "InspectionControls"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.Parent = player:WaitForChild("PlayerGui")
local reticle = Instance.new("Frame")
reticle.Name = "Reticle"
reticle.AnchorPoint = Vector2.new(.5, .5)
reticle.Position = UDim2.fromScale(.5, .5)
reticle.Size = UDim2.fromOffset(4, 4)
reticle.BackgroundColor3 = Color3.fromRGB(245, 240, 228)
reticle.BorderSizePixel = 0
reticle.Parent = gui
local circle = Instance.new("UICorner")
circle.CornerRadius = UDim.new(1, 0)
circle.Parent = reticle
local hint = Instance.new("TextLabel")
hint.AnchorPoint = Vector2.new(.5, 1)
hint.Position = UDim2.new(.5, 0, 1, -58)
hint.Size = UDim2.fromOffset(255, 30)
hint.BackgroundColor3 = Color3.fromRGB(37, 32, 27)
hint.BackgroundTransparency = .16
hint.TextColor3 = Color3.fromRGB(245, 224, 185)
hint.Font = Enum.Font.GothamBold
hint.TextSize = 13
hint.Visible = false
hint.Parent = gui
local highlight = Instance.new("Highlight")
highlight.FillTransparency = .91
highlight.FillColor = Color3.fromRGB(232, 175, 97)
highlight.OutlineColor = Color3.fromRGB(240, 198, 121)
highlight.OutlineTransparency = .25
highlight.DepthMode = Enum.HighlightDepthMode.Occluded
highlight.Enabled = false
highlight.Parent = lift

local function context()
    local character = player.Character
    local root = character and character:FindFirstChild("HumanoidRootPart")
    local humanoid = character and character:FindFirstChildOfClass("Humanoid")
    local target = serviceTargets[garage:GetAttribute("Stage")]
    if target and root and humanoid and humanoid.Health > 0
        and (root.Position - wheelPoint.Position).Magnitude < 7.5 then
        return humanoid, target
    end
    return nil, nil
end

local function stopInspection()
    if loweredHumanoid and loweredHumanoid.Parent then loweredHumanoid.CameraOffset = savedOffset end
    loweredHumanoid = nil
    savedOffset = nil
    active = false
end

Input.InputBegan:Connect(function(action, processed)
    if processed or action.KeyCode ~= Enum.KeyCode.V then return end
    local humanoid = context()
    if active then
        stopInspection()
    elseif humanoid then
        active = true
        loweredHumanoid = humanoid
        savedOffset = humanoid.CameraOffset
    end
end)

player.CameraMode = Enum.CameraMode.LockFirstPerson
RunService:BindToRenderStep("MotorBayFirstPerson", Enum.RenderPriority.Camera.Value + 1, function(dt)
    local camera = workspace.CurrentCamera
    if camera then
        camera.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
        camera.FieldOfView = fov
    end
    local humanoid, target = context()
    if active and humanoid ~= loweredHumanoid then stopInspection() end
    hint.Visible = target ~= nil and Input.KeyboardEnabled
    hint.Text = active and "V  /  EXIT INSPECTION" or "V  /  INSPECT AT EYE LEVEL"
    highlight.Adornee = active and target or nil
    highlight.Enabled = active and target ~= nil
    if active and humanoid then
        humanoid.CameraOffset = humanoid.CameraOffset:Lerp(
            savedOffset + Vector3.new(0, -.42, 0), 1 - math.exp(-12 * dt))
    end
end)
