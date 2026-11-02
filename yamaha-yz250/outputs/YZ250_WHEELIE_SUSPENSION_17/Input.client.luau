local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local gui=Instance.new('ScreenGui');gui.Name='YZ250_DriveHUD';gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild('PlayerGui')
local label=Instance.new('TextLabel');label.Size=UDim2.fromOffset(520,78);label.Position=UDim2.new(0.5,-260,1,-90)
label.BackgroundColor3=Color3.fromRGB(16,20,28);label.BackgroundTransparency=0.15;label.TextColor3=Color3.new(1,1,1)
label.Font=Enum.Font.GothamMedium;label.TextSize=17;label.Visible=false;label.Parent=gui
local corner=Instance.new('UICorner');corner.CornerRadius=UDim.new(0,10);corner.Parent=label
local elapsed=0
Run.Heartbeat:Connect(function(dt)
 elapsed+=dt;if elapsed<0.08 then return end;elapsed=0
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart
 local bike=seat and seat.Parent
 if not bike or bike:GetAttribute('YZ250_DriveVersion')~=14 then label.Visible=false;return end
 label.Visible=true
 local throttle,steer=seat.ThrottleFloat,seat.SteerFloat
 if not UIS:GetFocusedTextBox() then
  if UIS:IsKeyDown(Enum.KeyCode.W) or UIS:IsKeyDown(Enum.KeyCode.Up) then throttle=1
  elseif UIS:IsKeyDown(Enum.KeyCode.S) or UIS:IsKeyDown(Enum.KeyCode.Down) then throttle=-1 end
  if UIS:IsKeyDown(Enum.KeyCode.A) or UIS:IsKeyDown(Enum.KeyCode.Left) then steer=-1
  elseif UIS:IsKeyDown(Enum.KeyCode.D) or UIS:IsKeyDown(Enum.KeyCode.Right) then steer=1 end
 else throttle=0;steer=0 end
 local brake=UIS:IsKeyDown(Enum.KeyCode.LeftShift) or UIS:IsKeyDown(Enum.KeyCode.RightShift)
 local wheelie=not UIS:GetFocusedTextBox() and UIS:IsKeyDown(Enum.KeyCode.F)
 bike.DriveInput:FireServer(throttle,steer,brake,wheelie)
 label.Text=('%d км/ч  •  W/S — газ/тормоз  •  A/D — руль\nShift — тормоз  •  F + W — вилли  •  Пробел — слезть'):format(bike:GetAttribute('SpeedKmh') or 0)
end)
