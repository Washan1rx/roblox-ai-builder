-- BikeInput (LocalScript), StarterPlayer.StarterPlayerScripts.BikeInput
local Players=game:GetService("Players")
local UIS=game:GetService("UserInputService")
local CAS=game:GetService("ContextActionService")
local RunService=game:GetService("RunService")
local player=Players.LocalPlayer
local gui=Instance.new("ScreenGui")
gui.Name="BikeHUD";gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild("PlayerGui")
local hud=Instance.new("TextLabel")
hud.Size=UDim2.fromOffset(760,76);hud.Position=UDim2.new(.5,-380,1,-92)
hud.BackgroundColor3=Color3.fromRGB(18,22,29);hud.BackgroundTransparency=.15
hud.TextColor3=Color3.new(1,1,1);hud.Font=Enum.Font.Gotham;hud.TextSize=15
hud.Parent=gui;hud.Visible=false
Instance.new("UICorner",hud).CornerRadius=UDim.new(0,9)
local debug=Instance.new("TextLabel")
debug.Size=UDim2.fromOffset(350,280);debug.Position=UDim2.fromOffset(16,100)
debug.BackgroundColor3=Color3.fromRGB(12,18,25);debug.BackgroundTransparency=.15
debug.TextColor3=Color3.fromRGB(180,240,210);debug.Font=Enum.Font.Code;debug.TextSize=15
debug.TextXAlignment=Enum.TextXAlignment.Left;debug.TextYAlignment=Enum.TextYAlignment.Top
debug.Parent=gui;debug.Visible=false
local showDebug=false
local focused=true
local shift=0
local reset=false
local sequence=0
local lastBike
local elapsed=0
local function currentBike()
 local c=player.Character
 local h=c and c:FindFirstChildOfClass("Humanoid")
 local seat=h and h.SeatPart
 local b=seat and seat.Parent
 if b and b:GetAttribute("ConstraintBikeVersion")==1 then return b end
end
local function down(k) return UIS:IsKeyDown(k) end
CAS:BindActionAtPriority("BikeShift",function(_,state,key)
 local b=currentBike()
 if not b or UIS:GetFocusedTextBox() then return Enum.ContextActionResult.Pass end
 if state==Enum.UserInputState.Begin then
  shift=(key.KeyCode==Enum.KeyCode.LeftControl or key.KeyCode==Enum.KeyCode.RightControl or key.KeyCode==Enum.KeyCode.Q) and -1 or 1
 end
 return Enum.ContextActionResult.Sink
end,false,3000,Enum.KeyCode.LeftShift,Enum.KeyCode.RightShift,Enum.KeyCode.LeftControl,Enum.KeyCode.RightControl,Enum.KeyCode.E,Enum.KeyCode.Q)
UIS.InputBegan:Connect(function(key,processed)
 if key.UserInputType==Enum.UserInputType.Keyboard then focused=true end
 local b=currentBike()
 if not b or processed or UIS:GetFocusedTextBox() then return end
 local c=require(b.BikeConfig).Controls
 if key.KeyCode==c.Debug then showDebug=not showDebug
 elseif key.KeyCode==c.Reset then reset=true end
end)
UIS.WindowFocusReleased:Connect(function() focused=false;shift=0;reset=false end)
UIS.WindowFocused:Connect(function() focused=true end)
RunService.Heartbeat:Connect(function(dt)
 local b=currentBike()
 if b~=lastBike then shift=0;reset=false;lastBike=b end
 hud.Visible=b~=nil
 debug.Visible=b~=nil and showDebug
 if not b then return end
 local c=require(b.BikeConfig)
 elapsed+=dt
 if elapsed<1/c.Network.InputHz then return end
 elapsed=0;sequence+=1
 local accept=focused and UIS:GetFocusedTextBox()==nil
 local steer=accept and ((down(Enum.KeyCode.D) and 1 or 0)-(down(Enum.KeyCode.A) and 1 or 0)) or 0
 local packet={
  throttle=accept and down(Enum.KeyCode.W) and 1 or 0,
  steer=steer,brake=accept and down(Enum.KeyCode.S) and 1 or 0,
  rearBrake=accept and down(c.Controls.RearBrake) and 1 or 0,
  clutch=accept and down(c.Controls.Clutch) or false,
  lean=accept and ((down(c.Controls.LeanBack) and 1 or 0)-(down(c.Controls.LeanForward) and 1 or 0)) or 0,
  shift=accept and shift or 0,reset=accept and reset,sequence=sequence,
 }
 b.DriveInput:FireServer(packet)
 shift=0;reset=false
 local gear=b:GetAttribute("Gear") or 0
 hud.Text=string.format("%d MPH   |   %d км/ч   |   %d RPM   |   %s\nW газ · S тормоз · B задний тормоз · C сцепление · Shift/Ctrl передачи · X/Z вес · F3 отладка",
  b:GetAttribute("SpeedMph") or 0,b:GetAttribute("SpeedKmh") or 0,b:GetAttribute("RPM") or 0,gear==0 and "N" or tostring(gear))
 local function v(name) return b:GetAttribute(name) or 0 end
 debug.Text=string.format(
  "  BIKE PHYSICS\n  Speed       %6.1f studs/s\n  RPM / Gear  %6.0f / %s\n  Throttle    %6.2f\n  Contact F/R %s / %s\n  Pitch       %6.1f deg\n  Pitch rate  %6.1f deg/s\n  Balance     %6.1f deg\n  Rear brake  %6.2f\n  Clutch      %6.2f\n  Fork / rear %.2f / %.2f\n  Rear slip   %6.2f\n  Fallen      %s",
  v("ForwardSpeed"),v("RPM"),gear==0 and "N" or tostring(gear),v("ThrottleInput"),
  tostring(b:GetAttribute("FrontGrounded")),tostring(b:GetAttribute("RearGrounded")),
  v("ActualPitchDegrees"),v("WheeliePitchRate"),v("BalancePoint"),v("RearBrakeInput"),
  v("ClutchEngagement"),v("FrontCompression"),v("RearCompression"),v("RearWheelSlip"),tostring(b:GetAttribute("Fallen")))
end)
script.Destroying:Connect(function() CAS:UnbindAction("BikeShift");gui:Destroy() end)

