-- A world-upright camera subject follows travel, not the seat's pitch/roll or suspension.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local target,bike,oldSubject,oldType,oldCamera
local groundY,position
local activeBody
local params=RaycastParams.new()
params.FilterType=Enum.RaycastFilterType.Exclude
params.RespectCanCollide=true
local function release()
 if not target then return end
 local camera=workspace.CurrentCamera
 if camera==oldCamera and camera.CameraSubject==target then
  local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
  camera.CameraSubject=(oldSubject and oldSubject.Parent and not oldSubject:IsA('Seat') and not oldSubject:IsA('VehicleSeat')) and oldSubject or h
  camera.CameraType=oldType
 end
 target:Destroy();target=nil;bike=nil;activeBody=nil
end
-- Change camera controllers before the next render phase, avoiding a stale VehicleCamera.
local connection=Run.Heartbeat:Connect(function(dt)
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart
 local riding=seat and seat.Parent
 if not riding or riding:GetAttribute('YZ250_StableRideVersion')~=28 then release();return end
 local body=riding:FindFirstChild('Chassis')
 if not body then release();return end
 local camera=workspace.CurrentCamera
 if riding~=bike or camera~=oldCamera then
  release();bike=riding;oldCamera=camera;oldSubject=camera.CameraSubject;oldType=camera.CameraType
  target=Instance.new('Part');target.Name='YZ250_CameraTarget28';target.Size=Vector3.one*.1
  target.Anchored=true;target.Transparency=1;target.CanCollide=false;target.CanTouch=false;target.CanQuery=false;target.Parent=workspace
  groundY=body.Position.Y-2.6;position=body.Position+Vector3.new(0,2.1,0)
  camera.CameraType=Enum.CameraType.Track
 end
 params.FilterDescendantsInstances={bike,player.Character,target}
 -- Read ground beneath the non-spinning rear reference; a wheelie does not raise the camera.
 local rear=bike.Physics.Rear.ContactReference.Value.WorldPosition
 local hit=workspace:Raycast(rear+Vector3.yAxis*6,-Vector3.yAxis*40,params)
 if hit and hit.Normal.Y>.35 then
  local delta=hit.Position.Y-groundY
  -- Ignore solver noise on flat ground; follow actual elevation changes smoothly.
  if math.abs(delta)>.08 then groundY+=delta*(1-math.exp(-4*dt)) end
 end
 local desired=Vector3.new(body.Position.X,groundY+4.7,body.Position.Z)
 if (desired-position).Magnitude>40 then position=desired else
  position=Vector3.new(desired.X,position.Y+(desired.Y-position.Y)*(1-math.exp(-4*dt)),desired.Z)
 end
 activeBody=body
 camera.CameraSubject=target
 bike:SetAttribute('CameraTargetY28',position.Y)
end)
Run:BindToRenderStep('YZ250_CameraFollow29',Enum.RenderPriority.Camera.Value-1,function()
 if target and activeBody and activeBody.Parent then
  local rendered=activeBody:GetRenderCFrame().Position
  target.CFrame=CFrame.new(rendered.X,position.Y,rendered.Z)
 end
end)
script.Destroying:Connect(function()
 connection:Disconnect();Run:UnbindFromRenderStep('YZ250_CameraFollow29');release()
end)
