-- Apply after drive 14 and pose 15, in Edit mode. Preserves a complete model backup.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:FindFirstChild('RiderPose'),'Drive 14 and pose 15 must be installed')
assert(not bike.Physics:FindFirstChild('Steering'),'Steering 16 already installed')
local backups=game.ServerStorage.YZ250_Backups
local copy=bike:Clone();copy.Name='YZ250_BEFORE_STEERING_16';copy.Parent=backups
local body=bike.Chassis;local physics=bike.Physics
local parts={};for _,p in bike:GetDescendants() do if p:IsA('BasePart') then table.insert(parts,p);p.Anchored=true end end
local right=body.CFrame.RightVector;local forward=body.CFrame.LookVector;local up=body.CFrame.UpVector
local rake=math.rad(27.7)
local axis=(up*math.cos(rake)-forward*math.sin(rake)).Unit
local clamp0=bike['H12_LOWER_FORK_CLAMP_-1'];local clamp1=bike['H12_LOWER_FORK_CLAMP_1']
local pivot=(clamp0.Position+clamp1.Position)/2-forward*0.20
local pivotFrame=CFrame.fromMatrix(pivot,right,axis,right:Cross(axis))
local function carrier(name,cf)
 local p=Instance.new('Part');p.Name=name;p.Size=Vector3.new(.15,.15,.15);p.CFrame=cf
 p.Transparency=1;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false;p.Massless=true;p.Anchored=true;p.Parent=physics
 table.insert(parts,p);return p
end
local steering=carrier('Steering',pivotFrame)
local fork=carrier('LowerFork',pivotFrame*CFrame.new(0,-1.4,0))
local function motor(name,a,b)
 local m=Instance.new('Motor6D');m.Name=name;m.Part0=a;m.Part1=b;m.C0=a.CFrame:ToObjectSpace(b.CFrame);m.Parent=b
 b:SetAttribute('BaseC0',m.C0);return m
end
motor('SteeringMotor',body,steering);motor('ForkMotor',steering,fork)
local moved={upper={},lower={}}
local function reattach(p,parent)
 for _,w in bike:GetDescendants() do
  if w:IsA('WeldConstraint') and (w.Part0==p or w.Part1==p) then w:Destroy() end
 end
 local w=Instance.new('WeldConstraint');w.Name='Steer_'..p.Name;w.Part0=parent;w.Part1=p;w.Parent=physics
end
for _,p in parts do
 if p:IsA('MeshPart') then
  local n=p.Name
  local lower=n=='ForkLower' or (n:match('^D05_FRONT_') and (n:find('AXLE') or n:find('COLLAR')))
   or n:match('^R09_Front_') or n:match('^R09_FORK_HOSE_GUIDE_')
  local upper=n=='ForkUpper_Fat' or n:match('^H12_') or n:match('^C10_RENTHAL_')
   or n:match('^C10_PAD_') or n=='R09_FRONT_BRAKE_HOSE'
  if lower then reattach(p,fork);table.insert(moved.lower,n)
  elseif upper then reattach(p,steering);table.insert(moved.upper,n) end
 end
end
local wheel=physics.Front;local wm=wheel.WheelMotor
wm.Part0=fork;wm.C0=fork.CFrame:ToObjectSpace(wheel.CFrame);wheel:SetAttribute('BaseC0',wm.C0)
local collider=physics.FrontWheelCollision;reattach(collider,fork)
local contact=wheel.ContactReference.Value;local contactWorld=contact.WorldCFrame
contact.Parent=steering;contact.WorldCFrame=contactWorld
bike.DriveController.Source=[====[-- Two contact raycast suspension with a server-authoritative arcade balance assist.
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
local steering=bike.Physics.Steering
local fork=bike.Physics.LowerFork
local steeringAngle=0
local rake=math.rad(bike:GetAttribute('SteeringRakeDegrees'))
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
 local wantedRoadAngle=steer*maxSteer
 local wantedShaftAngle=math.clamp(math.atan(math.tan(wantedRoadAngle)/math.cos(rake)),-math.rad(36),math.rad(36))
 steeringAngle+=(wantedShaftAngle-steeringAngle)*(1-math.exp(-10*dt))
 steering.SteeringMotor.C0=steering:GetAttribute('BaseC0')*CFrame.Angles(0,-steeringAngle,0)
 local steeredWheelFrame=body.CFrame*steering.SteeringMotor.C0*fork:GetAttribute('BaseC0')*wheels[1]:GetAttribute('BaseC0')
 local steeredForward=steeredWheelFrame.LookVector
 local steerAngle=math.atan2(steeredForward:Dot(right),steeredForward:Dot(forward))
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,math.clamp(wheels[1]:GetAttribute('Compression') or 0,-0.18,0.18),0)
 bike:SetAttribute('SteeringShaftDegrees',math.deg(steeringAngle))
 bike:SetAttribute('FrontRoadDegrees',math.deg(steerAngle))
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
   if i==1 then motor.C0=base*CFrame.Angles(spin,0,0)
   else motor.C0=base*CFrame.new(0,math.clamp(w:GetAttribute('Compression') or 0,-0.18,0.18),0)*CFrame.Angles(spin,0,0) end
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
]====]
bike.RiderPose.Source=[====[-- R15 rider pose, replicated IK targets. Restores the avatar on dismount.
local bike=script.Parent
local seat=bike:WaitForChild('DriverSeat')
local chassis=bike:WaitForChild('Chassis')
local active
local function cleanup()
 if not active then return end
 for _,ik in active.controls do ik:Destroy() end
 if active.weld and active.weld.Parent then active.weld.C0=active.weldC0 end
 for _,a in active.attachments do a:Destroy() end
 if active.humanoid.Parent then active.humanoid.AutoRotate=active.autoRotate end
 active=nil
 bike:SetAttribute('RiderPoseActive',false)
end
local function attachment(parent,name,worldPosition)
 local a=Instance.new('Attachment');a.Name='YZ250_Pose_'..name
 a.Position=parent.CFrame:PointToObjectSpace(worldPosition);a.Parent=parent
 table.insert(active.attachments,a);return a
end
local function pose()
 cleanup()
 local h=seat.Occupant
 if not h or not h.Parent then return end
 local c=h.Parent
 active={humanoid=h,autoRotate=h.AutoRotate,controls={},joints={},attachments={}}
 h.AutoRotate=false
 if h.RigType~=Enum.HumanoidRigType.R15 then
  -- R6 has no elbow/knee joints: keep its normal seat animation.
  bike:SetAttribute('RiderPoseRig','R6: standard seat pose')
  return
 end
 bike:SetAttribute('RiderPoseRig','R15')
 local session=active
 task.spawn(function()
  local weld=seat:WaitForChild('SeatWeld',2)
  if weld and active==session and seat.Occupant==h then
   session.weld=weld;session.weldC0=weld.C0
   weld.C0=CFrame.new(0,-0.85,-0.05)*weld.C0
  end
 end)
 local function limb(side,isLeg,sign)
  local root=c:FindFirstChild(side..(isLeg and 'UpperLeg' or 'UpperArm'))
  local tip=c:FindFirstChild(side..(isLeg and 'Foot' or 'Hand'))
  if not root or not tip then return end
  local part=bike:FindFirstChild((isLeg and 'R09_FOOTPEG_CAGE_' or 'H12_ROUND_GRIP_')..sign,true)
  if not part then return end
  local right=chassis.CFrame.RightVector
  local forward=chassis.CFrame.LookVector
  local up=chassis.CFrame.UpVector
  local sideSign=side=='Left' and -1 or 1
  local point=part.Position+up*(isLeg and (tip.Size.Y*0.5+0.04) or 0.06)
  if isLeg then point+=forward*0.12 end
  local target=attachment(part,side..(isLeg and 'Foot' or 'Hand'),point)
  target.WorldCFrame=CFrame.lookAt(point,point+forward,up)
  -- Knees forward, elbows outward. Poles move with the motorcycle.
  local polePoint
  if isLeg then polePoint=part.Position+forward*1.8+up*1.4+right*(sideSign*0.25)
  else polePoint=part.Position-forward*0.9+up*0.25+right*(sideSign*1.4) end
  local pole=attachment(chassis,side..(isLeg and 'Knee' or 'Elbow'),polePoint)
  local ik=Instance.new('IKControl');ik.Name='YZ250_'..side..(isLeg and 'Leg' or 'Arm')
  ik.ChainRoot=root;ik.EndEffector=tip;ik.Target=target;ik.Pole=pole
  ik.Type=Enum.IKControlType.Position
  ik.Priority=100;ik.Weight=1;ik.SmoothTime=isLeg and 0.08 or 0.035;ik.Enabled=true;ik.Parent=h
  table.insert(active.controls,ik)
 end
 limb('Left',false,'1');limb('Right',false,'-1')
 limb('Left',true,'1');limb('Right',true,'-1')
 bike:SetAttribute('RiderPoseActive',true)
end
seat:GetPropertyChangedSignal('Occupant'):Connect(pose)
script.Destroying:Connect(cleanup)
pose()
]====]
bike:SetAttribute('YZ250_SteeringVersion',16);bike:SetAttribute('SteeringRakeDegrees',27.7)
for _,p in parts do p.Anchored=false end
return game.HttpService:JSONEncode({installed=true,pivot={pivot.X,pivot.Y,pivot.Z},rake=27.7,upper_parts=moved.upper,lower_parts=moved.lower})
