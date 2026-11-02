local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local CAS=game:GetService('ContextActionService')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local gui=Instance.new('ScreenGui');gui.Name='YZ250_DriveHUD';gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild('PlayerGui')
local label=Instance.new('TextLabel');label.Size=UDim2.fromOffset(620,92);label.Position=UDim2.new(0.5,-310,1,-110)
label.BackgroundColor3=Color3.fromRGB(16,20,28);label.BackgroundTransparency=.15;label.TextColor3=Color3.new(1,1,1)
label.Font=Enum.Font.GothamMedium;label.TextSize=15;label.Visible=false;label.Parent=gui
local corner=Instance.new('UICorner');corner.CornerRadius=UDim.new(0,10);corner.Parent=label
local function currentBike()
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart
 local bike=seat and seat.Parent
 if bike and bike:GetAttribute('YZ250_DriveVersion')==14 then return bike,seat end
end
local mode=false
local lastSeat
local reset=false
local focusedWindow=true
local gasValue,brakeValue=0,0
local reverse=false
local wasBack=false
-- Consume Shift only while riding, so Roblox Shift Lock cannot steal this control.
CAS:BindActionAtPriority('YZ250_HoldWheelie',function()
 return currentBike() and not UIS:GetFocusedTextBox() and Enum.ContextActionResult.Sink or Enum.ContextActionResult.Pass
end,false,3000,Enum.KeyCode.LeftShift,Enum.KeyCode.RightShift)
UIS.InputBegan:Connect(function(input,processed)
 -- A delivered keyboard event also restores focus for Studio's injected play-test input.
 if input.UserInputType==Enum.UserInputType.Keyboard then focusedWindow=true end
 if processed or UIS:GetFocusedTextBox() or not currentBike() then return end
 if input.KeyCode==Enum.KeyCode.R then reset=true;mode=false end
end)
UIS.WindowFocusReleased:Connect(function()
 focusedWindow=false;mode=false;gasValue=0;brakeValue=0;reverse=false
 local bike=currentBike()
 if bike then bike.DriveInput:FireServer(0,0,0,false,false) end
end)
UIS.WindowFocused:Connect(function() focusedWindow=true end)
local function down(a,b) return UIS:IsKeyDown(a) or (b and UIS:IsKeyDown(b)) end
local function approach(value,target,step)
 return value+math.clamp(target-value,-step,step)
end
local elapsed=0
Run.Heartbeat:Connect(function(dt)
 elapsed+=dt;if elapsed<.033 then return end;local sampleDt=elapsed;elapsed=0
 local bike,seat=currentBike()
 if seat~=lastSeat then
  mode=false;reset=false;gasValue=0;brakeValue=0;reverse=false;wasBack=false;lastSeat=seat
 end
 if not bike then label.Visible=false;return end
 label.Visible=true
 local accepting=focusedWindow and UIS:GetFocusedTextBox()==nil
 local t,s=0,0
 local back=false
 local digitalBack=false
 local forward=false
 if accepting then
  t=seat.ThrottleFloat;s=seat.SteerFloat
  forward=down(Enum.KeyCode.W,Enum.KeyCode.Up)
  digitalBack=down(Enum.KeyCode.S,Enum.KeyCode.Down)
  back=digitalBack or t<-.02
  if forward then t=1 elseif digitalBack then t=-1 end
  if down(Enum.KeyCode.A,Enum.KeyCode.Left) then s=-1
  elseif down(Enum.KeyCode.D,Enum.KeyCode.Right) then s=1 end
 end
 -- No latch or F toggle: mode is recomputed from physical Shift state every packet.
 mode=accepting and down(Enum.KeyCode.LeftShift,Enum.KeyCode.RightShift) or false
 if reset then mode=false end
 if back and not wasBack then
  reverse=not mode and not forward and math.abs(bike:GetAttribute('ForwardSpeed') or 0)<1
   and (bike:GetAttribute('WheelieDegrees') or 0)<3
 end
 if not back or forward or mode then reverse=false end
 wasBack=back
 local requestedBrake=back and not reverse and (digitalBack and 1 or math.max(-t,0)) or 0
 -- W+S deliberately preserves the brake. Braking wins over drive force on the server.
 local requestedGas=math.max(t,0)
 if back and not forward then requestedGas=0 end
 gasValue=approach(gasValue,requestedGas,sampleDt/(requestedGas>gasValue and .07 or .035))
 brakeValue=approach(brakeValue,requestedBrake,sampleDt/(requestedBrake>brakeValue and .055 or .035))
 local command=reverse and math.min(t,0) or gasValue
 bike.DriveInput:FireServer(command,s,brakeValue,mode,reset);reset=false
 label.Text=('%d MPH  •  %d км/ч  •  Вилли: %s  •  %.0f°\nУдерживай Shift — вилли  •  W — газ  •  S — тормоз  •  A/D — руль\nОтпусти Shift — опустить переднее колесо  •  R — сброс  •  Пробел — слезть'):format(
  bike:GetAttribute('SpeedMph') or 0,bike:GetAttribute('SpeedKmh') or 0,
  mode and 'SHIFT ЗАЖАТ' or 'ВЫКЛ',bike:GetAttribute('WheelieDegrees') or 0)
end)
script.Destroying:Connect(function() CAS:UnbindAction('YZ250_HoldWheelie') end)
