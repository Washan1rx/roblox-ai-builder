-- Run once in Studio Command Bar in Edit mode. Keeps version 13 in ServerStorage.
assert(not workspace:FindFirstChild('YZ250_DRIVE_14'),'Drive version 14 already exists')
local source=workspace:FindFirstChild('YZ250_SUPERMOTO_CONTROLS_REPAIR_12')
assert(source and source:FindFirstChild('R09_FRONT_ROAD_TIRE'),'Static version 12/13 missing')
local bike=source:Clone();bike.Name='YZ250_DRIVE_14'
local parts={};for _,p in bike:GetDescendants() do if p:IsA('BasePart') then p.Anchored=true;table.insert(parts,p) end end
local old=bike:FindFirstChild('YZ250_StaticWelds');if old then old:Destroy() end
local front=bike.R09_FRONT_ROAD_TIRE;local rear=bike.R09_REAR_ROAD_TIRE
local mid=(front.Position+rear.Position)/2
local dir=Vector3.new(front.Position.X-rear.Position.X,0,front.Position.Z-rear.Position.Z).Unit
local chassis=Instance.new('Part');chassis.Name='Chassis';chassis.Size=Vector3.new(0.95,1.35,(front.Position-rear.Position).Magnitude*0.78)
chassis.CFrame=CFrame.lookAt(mid+Vector3.new(0,1.35,0),mid+Vector3.new(0,1.35,0)+dir)
chassis.Transparency=1;chassis.Anchored=true;chassis.CanCollide=true;chassis.CanTouch=false
chassis.CustomPhysicalProperties=PhysicalProperties.new(4,0.4,0,100,100);chassis.RootPriority=127;chassis.Parent=bike
local folder=Instance.new('Folder');folder.Name='Physics';folder.Parent=bike
local function weld(a,b,parent)
 local w=Instance.new('WeldConstraint');w.Part0=a;w.Part1=b;w.Parent=parent or folder
end
local function wheel(name,tire)
 local hub=Instance.new('Part');hub.Name=name;hub.Size=Vector3.new(0.2,0.2,0.2)
 hub.CFrame=CFrame.new(tire.Position)*chassis.CFrame.Rotation;hub.Transparency=1;hub.Anchored=true;hub.Massless=true
 hub.CanCollide=false;hub.CanTouch=false;hub.CanQuery=false;hub.Parent=folder
 local motor=Instance.new('Motor6D');motor.Name='WheelMotor';motor.Part0=chassis;motor.Part1=hub
 motor.C0=chassis.CFrame:ToObjectSpace(hub.CFrame);motor.Parent=hub;hub:SetAttribute('BaseC0',motor.C0)
 local radius=math.max(tire.Size.X,tire.Size.Y)/2;hub:SetAttribute('Radius',radius);hub:SetAttribute('RayRest',radius+0.7)
 local contact=Instance.new('Attachment');contact.Name='Contact';contact.Position=chassis.CFrame:PointToObjectSpace(tire.Position+Vector3.new(0,0.7,0));contact.Parent=chassis
 -- ObjectValue gives the wheel a stable reference to its chassis-mounted force point.
 local ref=Instance.new('ObjectValue');ref.Name='ContactReference';ref.Value=contact;ref.Parent=hub
 local spring=Instance.new('VectorForce');spring.Name='Spring';spring.Attachment0=contact;spring.RelativeTo=Enum.ActuatorRelativeTo.World;spring.ApplyAtCenterOfMass=false;spring.Parent=hub
 local collider=Instance.new('Part');collider.Name=name..'WheelCollision';collider.Shape=Enum.PartType.Cylinder
 collider.Size=Vector3.new(tire.Size.Z,2*radius,2*radius);collider.CFrame=hub.CFrame
 collider.Transparency=1;collider.Anchored=true;collider.Massless=true;collider.CanTouch=false
 collider.CustomPhysicalProperties=PhysicalProperties.new(0.01,0,0,100,100);collider.Parent=folder;weld(chassis,collider)
 return hub
end
local frontHub=wheel('Front',front);local rearHub=wheel('Rear',rear)
local groups={front=0,rear=0,body=0}
for _,p in parts do
 p.Massless=true;p.RootPriority=0;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false
 if p:IsA('MeshPart') then p.RenderFidelity=Enum.RenderFidelity.Automatic end
 local n=p.Name
 local rotating=(n:match('^SM06_') or n:match('^R04_') or n:match('^D05_')) and not n:find('AXLE') and not n:find('COLLAR')
 rotating=rotating or (n:match('^R09_') and (n:find('ROAD_TIRE') or n:find('BEAD_LINE')))
 local isRearSprocket=n:match('^C10_SPROCKET_') or n=='C10_REAR_44T_SPROCKET'
 if rotating and n:find('FRONT') then weld(frontHub,p);groups.front+=1
 elseif (rotating and n:find('REAR')) or isRearSprocket then weld(rearHub,p);groups.rear+=1
 else weld(chassis,p);groups.body+=1 end
end
local seat=Instance.new('VehicleSeat');seat.Name='DriverSeat';seat.Size=Vector3.new(1.05,0.3,1.45)
local seatPos=bike.Seat_Regular.Position+Vector3.new(0,0.35,0)
seat.CFrame=CFrame.lookAt(seatPos,seatPos+dir);seat.Transparency=1;seat.Anchored=true;seat.Massless=true
seat.CanCollide=false;seat.CanTouch=false;seat.CanQuery=false;seat.HeadsUpDisplay=false;seat.MaxSpeed=0;seat.Torque=0;seat.TurnSpeed=0;seat.Parent=bike;weld(chassis,seat)
local prompt=Instance.new('ProximityPrompt');prompt.Name='Mount';prompt.ActionText='Сесть';prompt.ObjectText='Yamaha YZ250';prompt.KeyboardKeyCode=Enum.KeyCode.E;prompt.MaxActivationDistance=10;prompt.RequiresLineOfSight=false;prompt.Parent=seat
local center=Instance.new('Attachment');center.Name='Center';center.Parent=chassis
local traction=Instance.new('VectorForce');traction.Name='Traction';traction.Attachment0=center;traction.RelativeTo=Enum.ActuatorRelativeTo.World;traction.ApplyAtCenterOfMass=true;traction.Parent=chassis
local balance=Instance.new('AlignOrientation');balance.Name='Balance';balance.Attachment0=center;balance.Mode=Enum.OrientationAlignmentMode.OneAttachment
balance.RigidityEnabled=false;balance.Responsiveness=16;balance.MaxAngularVelocity=6;balance.CFrame=chassis.CFrame.Rotation;balance.MaxTorque=100000;balance.Parent=chassis
local remote=Instance.new('RemoteEvent');remote.Name='DriveInput';remote.Parent=bike
local config=Instance.new('ModuleScript');config.Name='Config';config.Source=[====[-- Studs, seconds. Adjust here; no cloud configuration required.
return {
 MaxSpeed=95, ReverseSpeed=12, Acceleration=34, BrakeAcceleration=75,
 LateralGrip=11, TireFriction=0.95, RollingResistance=1.5, AirDrag=0.003,
 SuspensionTravel=0.7, SuspensionSag=0.35, SuspensionDamping=0.9,
 MaxSteerDegrees=32, MinSteerDegrees=7, SteeringSpeedScale=28,
 MaxLeanDegrees=34, BalanceResponse=16, InputTimeout=0.65,
}
]====];config.Parent=bike
local controller=Instance.new('Script');controller.Name='DriveController';controller.Source=[====[-- Two contact raycast suspension with a server-authoritative arcade balance assist.
local RunService=game:GetService('RunService')
local Players=game:GetService('Players')
local bike=script.Parent
local cfg=require(bike.Config)
local body=bike.Chassis
local seat=bike.DriverSeat
local remote=bike.DriveInput
local balance=body.Balance
balance.Responsiveness=cfg.BalanceResponse
local traction=body.Traction
local wheels={bike.Physics.Front,bike.Physics.Rear}
local rayParams=RaycastParams.new()
rayParams.FilterType=Enum.RaycastFilterType.Exclude
rayParams.RespectCanCollide=true
local input={throttle=0,steer=0,brake=false,time=0}
local spawn=body.CFrame
local heading=Vector3.new(body.CFrame.LookVector.X,0,body.CFrame.LookVector.Z).Unit
local yaw=math.atan2(-heading.X,-heading.Z)
local roll=0
local spin=0
local animationClock=0
local lastRemote=0
local function owner()
 local h=seat.Occupant
 return h and Players:GetPlayerFromCharacter(h.Parent)
end
local function finite(n) return typeof(n)=='number' and n==n and math.abs(n)<math.huge end
remote.OnServerEvent:Connect(function(player,t,s,b)
 if owner()~=player or not finite(t) or not finite(s) or typeof(b)~='boolean' then return end
 local now=os.clock();if now-lastRemote<0.025 then return end;lastRemote=now
 input={throttle=math.clamp(t,-1,1),steer=math.clamp(s,-1,1),brake=b,time=now}
end)
seat:GetPropertyChangedSignal('Occupant'):Connect(function()
 input={throttle=0,steer=0,brake=false,time=0}
 body:SetNetworkOwner(nil)
 bike:SetAttribute('Rider',owner() and owner().UserId or 0)
end)
seat.Mount.Triggered:Connect(function(player)
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local hrp=player.Character and player.Character:FindFirstChild('HumanoidRootPart')
 if not seat.Occupant and h and h.Health>0 and hrp and (hrp.Position-seat.Position).Magnitude<12 then seat:Sit(h) end
end)
body:SetNetworkOwner(nil)
bike:SetAttribute('ControllerReady',true)
RunService.PreSimulation:Connect(function(dt)
 dt=math.min(dt,0.05)
 if not body.Parent then return end
 local rider=owner()
 local active=rider~=nil and os.clock()-input.time<cfg.InputTimeout
 local throttle=active and input.throttle or 0
 local steer=active and input.steer or 0
 local braking=(active and input.brake) or not rider
 rayParams.FilterDescendantsInstances=rider and {bike,rider.Character} or {bike}
 local mass=body.AssemblyMass
 local gravity=workspace.Gravity
 local velocity=body.AssemblyLinearVelocity
 local forward=Vector3.new(body.CFrame.LookVector.X,0,body.CFrame.LookVector.Z)
 if forward.Magnitude<0.01 then forward=heading else forward=forward.Unit end
 local right=forward:Cross(Vector3.yAxis).Unit
 local speed=velocity:Dot(forward)
 local contacts=0
 local normal=Vector3.zero
 for _,w in wheels do
  local a=w.ContactReference.Value
  local origin=a.WorldPosition
  local rest=w:GetAttribute('RayRest')
  local hit=workspace:Raycast(origin,Vector3.new(0,-(rest+cfg.SuspensionTravel),0),rayParams)
  local force=Vector3.zero
  if hit and hit.Normal.Y>0.35 then
   contacts+=1;normal+=hit.Normal
   local k=mass*gravity/(2*cfg.SuspensionSag)
   local damping=2*math.sqrt(k*mass/2)*cfg.SuspensionDamping
   local compression=rest-hit.Distance
   local pointVelocity=body:GetVelocityAtPosition(origin):Dot(hit.Normal)
   local lift=math.clamp(mass*gravity/2+k*compression-damping*pointVelocity,0,mass*gravity*2.5)
   force=hit.Normal*lift
   w:SetAttribute('Compression',math.clamp(compression,-cfg.SuspensionTravel,cfg.SuspensionTravel))
  else w:SetAttribute('Compression',-cfg.SuspensionTravel) end
  w.Spring.Force=force
 end
 local acceleration=0
 if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((cfg.MaxSpeed-speed)/10,0,1)
 elseif throttle<0 then
  if speed>1 then acceleration=-cfg.BrakeAcceleration*math.abs(throttle)
  else acceleration=-cfg.Acceleration*0.45*math.abs(throttle)*math.clamp((cfg.ReverseSpeed+speed)/5,0,1) end
 end
 if braking then acceleration=-math.clamp(speed*12,-cfg.BrakeAcceleration,cfg.BrakeAcceleration)
 elseif math.abs(throttle)<0.05 then acceleration=-math.clamp(speed*2,-cfg.RollingResistance,cfg.RollingResistance) end
 acceleration-=speed*math.abs(speed)*cfg.AirDrag
 local sideSpeed=velocity:Dot(right)
 local lateral=math.clamp(-sideSpeed*cfg.LateralGrip,-gravity*cfg.TireFriction,gravity*cfg.TireFriction)
 traction.Force=contacts>0 and mass*(forward*acceleration+right*lateral) or Vector3.zero
 local maxSteer=math.rad(math.max(cfg.MinSteerDegrees,cfg.MaxSteerDegrees/(1+math.abs(speed)/cfg.SteeringSpeedScale)))
 local steerAngle=steer*maxSteer
 local wheelbase=bike:GetAttribute('Wheelbase')
 local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase,-1.6,1.6) or 0
 yaw-=yawRate*dt
 local targetRoll=-math.clamp(math.atan(speed*yawRate/gravity),-math.rad(cfg.MaxLeanDegrees),math.rad(cfg.MaxLeanDegrees))
 roll+=(targetRoll-roll)*(1-math.exp(-7*dt))
 local up=contacts>0 and normal.Unit or Vector3.yAxis
 local dir=CFrame.Angles(0,yaw,0).LookVector
 dir=(dir-up*dir:Dot(up)).Unit
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(0,0,roll)
 balance.MaxTorque=mass*gravity*wheelbase*(contacts>0 and 8 or 0.6)
 animationClock+=dt
 spin=(spin-speed/wheels[1]:GetAttribute('Radius')*dt)%(2*math.pi)
 if animationClock>1/25 then
  animationClock=0
  for i,w in wheels do
   local motor=w.WheelMotor
   local base=w:GetAttribute('BaseC0')
   motor.C0=base*CFrame.new(0,math.clamp(w:GetAttribute('Compression') or 0,-0.18,0.18),0)
    *CFrame.Angles(0,i==1 and -steerAngle or 0,0)*CFrame.Angles(spin,0,0)
  end
  bike:SetAttribute('SpeedKmh',math.floor(math.abs(speed)*1.008+0.5))
  bike:SetAttribute('GroundContacts',contacts)
 end
 if body.Position.Y < -80 then
  body.CFrame=spawn+Vector3.new(0,2,0)
  body.AssemblyLinearVelocity=Vector3.zero;body.AssemblyAngularVelocity=Vector3.zero
  heading=Vector3.new(spawn.LookVector.X,0,spawn.LookVector.Z).Unit
  yaw=math.atan2(-heading.X,-heading.Z);roll=0
 end
end)
]====];controller.Parent=bike
local scripts=game.StarterPlayer.StarterPlayerScripts
local existing=scripts:FindFirstChild('YZ250_DriveInput');assert(not existing,'YZ250 input script already exists')
local client=Instance.new('LocalScript');client.Name='YZ250_DriveInput';client.Source=[====[local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local gui=Instance.new('ScreenGui');gui.Name='YZ250_DriveHUD';gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild('PlayerGui')
local label=Instance.new('TextLabel');label.Size=UDim2.fromOffset(430,62);label.Position=UDim2.new(0.5,-215,1,-90)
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
 bike.DriveInput:FireServer(throttle,steer,brake)
 label.Text=('%d км/ч  •  W/S — газ/тормоз  •  A/D — руль\nShift — тормоз  •  Пробел — слезть'):format(bike:GetAttribute('SpeedKmh') or 0)
end)
]====];client.Parent=scripts
bike.PrimaryPart=chassis;bike:SetAttribute('YZ250_DriveVersion',14);bike:SetAttribute('Wheelbase',(front.Position-rear.Position).Magnitude)
bike:SetAttribute('YZ250_AssemblyMode','Raycast suspension with assisted balance');bike:SetAttribute('SpeedKmh',0)
local backups=game.ServerStorage:FindFirstChild('YZ250_Backups');if not backups then backups=Instance.new('Folder');backups.Name='YZ250_Backups';backups.Parent=game.ServerStorage end
source.Name='YZ250_STATIC_BEFORE_DRIVE_14';source.Parent=backups
bike.Parent=workspace
for _,p in bike:GetDescendants() do if p:IsA('BasePart') then p.Anchored=false end end
game.Selection:Set({bike})
return game.HttpService:JSONEncode({installed=true,visual_parts=#parts,wheel_groups=groups,wheelbase=bike:GetAttribute('Wheelbase'),backup=source:GetFullName()})
