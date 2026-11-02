local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local gui=Instance.new('ScreenGui');gui.Name='YZ250_DriveHUD';gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild('PlayerGui')
local label=Instance.new('TextLabel');label.Size=UDim2.fromOffset(600,82);label.Position=UDim2.new(0.5,-300,1,-100)
label.BackgroundColor3=Color3.fromRGB(16,20,28);label.BackgroundTransparency=.15;label.TextColor3=Color3.new(1,1,1)
label.Font=Enum.Font.GothamMedium;label.TextSize=16;label.Visible=false;label.Parent=gui
local corner=Instance.new('UICorner');corner.CornerRadius=UDim.new(0,10);corner.Parent=label
local mode=false
local lastSeat
local reset=false
UIS.InputBegan:Connect(function(input,processed)
 if processed or UIS:GetFocusedTextBox() then return end
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart
 if not seat or seat.Parent:GetAttribute('YZ250_DriveVersion')~=14 then return end
 if input.KeyCode==Enum.KeyCode.F then mode=not mode
 elseif input.KeyCode==Enum.KeyCode.R then reset=true;mode=false end
end)
local elapsed=0
local gasValue=0
local brakeValue=0
Run.Heartbeat:Connect(function(dt)
 elapsed+=dt;if elapsed<.04 then return end;local sampleDt=elapsed;elapsed=0
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart;local bike=seat and seat.Parent
 if seat~=lastSeat then mode=false;reset=false;gasValue=0;brakeValue=0;lastSeat=seat end
 if not bike or bike:GetAttribute('YZ250_DriveVersion')~=14 then label.Visible=false;return end
 label.Visible=true
 local t,s=seat.ThrottleFloat,seat.SteerFloat
 local focused=UIS:GetFocusedTextBox()~=nil
 if not focused then
  if UIS:IsKeyDown(Enum.KeyCode.W) or UIS:IsKeyDown(Enum.KeyCode.Up) then t=1
  elseif UIS:IsKeyDown(Enum.KeyCode.S) or UIS:IsKeyDown(Enum.KeyCode.Down) then t=-1 end
  if UIS:IsKeyDown(Enum.KeyCode.A) or UIS:IsKeyDown(Enum.KeyCode.Left) then s=-1
  elseif UIS:IsKeyDown(Enum.KeyCode.D) or UIS:IsKeyDown(Enum.KeyCode.Right) then s=1 end
 else t=0;s=0 end
 local brake=not focused and (UIS:IsKeyDown(Enum.KeyCode.LeftShift) or UIS:IsKeyDown(Enum.KeyCode.RightShift))
 local requestedGas=math.max(t,0)
 local wantReverse=t<0 and (bike:GetAttribute('ForwardSpeed') or 0)<1 and (bike:GetAttribute('WheelieDegrees') or 0)<3 and not brake
 local requestedBrake=wantReverse and 0 or (brake and 1 or math.max(-t,0))
 local function approach(value,target,step)
  if target>value then return math.min(target,value+step) else return math.max(target,value-step) end
 end
 gasValue=approach(gasValue,requestedGas,sampleDt/(requestedGas>gasValue and .14 or .055))
 brakeValue=approach(brakeValue,requestedBrake,sampleDt/(requestedBrake>brakeValue and .12 or .055))
 -- Preserve reverse when already stopped; S acts as a proportional rear brake while moving.
 local command=gasValue
 if wantReverse then command=t end
 bike.DriveInput:FireServer(command,s,brakeValue,mode,reset);reset=false
 label.Text=('%d км/ч  •  Вилли: %s  •  Угол: %.0f°\nF — режим  •  W — газ  •  S / Shift — тормоз  •  A/D — баланс\nПробел — слезть  •  R — вернуть мотоцикл'):format(bike:GetAttribute('SpeedKmh') or 0,mode and 'ВКЛ' or 'ВЫКЛ',bike:GetAttribute('WheelieDegrees') or 0)
end)
