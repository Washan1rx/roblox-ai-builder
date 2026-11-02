local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_ShiftReferenceVersion')==21,'Version 21 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_REFINEMENT_22') then
 local c=b:Clone();c.Name='YZ250_BEFORE_REFINEMENT_22';c.Parent=f
 local p=sp.YZ250_RiderPose:Clone();p.Name='YZ250_POSE_BEFORE_REFINEMENT_22';p.Parent=f
end
b.SuspensionConfig.Source=[====[-- Tuning from the supplied recording; angles are degrees and speeds are studs/s.
return {
 FrontVisualExtension=.10, FrontVisualCompression=.65,
 FrontSagRate=0.32, RearSagRate=0.42, Travel=0.80, Extension=0.35,
 BumpStart=0.50, DampingRatio=0.82, MotionResponse=14,
 BalanceEntry=52, BalanceFullStart=65, BalanceFullEnd=87, BalanceExit=102,
 BalanceDriveReduction=.50, BalanceDamping=5, BalanceRiseRate=32, BalanceDropRate=150,
 BalanceGravityReduction=.80, BalanceOffGasReduction=.65,
 WheelieLeanDegrees=24, WheelieLeanResponse=10, WheelieLeanReturn=8,
 WheelieYawCoupling=.45,
 MaxWheelieDegrees=180, BalancePointDegrees=72,
 PitchDriveAcceleration=360, PitchGravityAcceleration=42, PitchBrakeAcceleration=600,
 OffGasPitchAcceleration=140, ThrottlePitchExponent=1.25,
 PitchDamping=2.2, MaxPitchRate=180, MaxPitchDropRate=220,
 ReleasePitchAcceleration=180, ReleasePitchDeceleration=90, ReleasePitchRate=70,
 RoadBrakeNormal=32, RoadBrakeWheelie=32,
 RoadDragNormal=0.0006, RoadDragWheelie=0.00045,
 RoadCoastNormal=0.8, RoadCoastWheelie=0.35,
 AccelerationFadeRange=60, WheelieBalanceResponse=40, WheelieTorqueFactor=24,
 WheelieAngle=32, WheelieMinSpeed=10, WheelieMaxSpeed=95,
 WheelieRiseResponse=3.2, WheelieLandResponse=6.5,
 WheelieSteeringFactor=0.55, WheelieMaxYawRate=0.85,
}
]====]
b.WheelieDynamics.Source=[====[-- Arcade-assisted dynamics calibrated against visible motion, not source-game code.
local D={}
local function smooth(a,b,x)
 local t=math.clamp((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
end
function D.balanceWeight(angle,cfg)
 local deg=math.deg(angle)
 return smooth(cfg.BalanceEntry,cfg.BalanceFullStart,deg)*(1-smooth(cfg.BalanceFullEnd,cfg.BalanceExit,deg))
end
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local gas=math.clamp(math.max(throttle,0),0,1)
 local b=math.clamp(brake,0,1)
 local weight=D.balanceWeight(angle,cfg)
 local lift=(grounded and speed>=cfg.WheelieMinSpeed) and gas^cfg.ThrottlePitchExponent or 0
 local drive=math.rad(cfg.PitchDriveAcceleration)*lift*(1-cfg.BalanceDriveReduction*weight)
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))*(1-cfg.BalanceGravityReduction*weight)
 local recovery=math.clamp((math.rad(95)-angle)/math.rad(25),0,1)
 local engineDrop=math.rad(cfg.OffGasPitchAcceleration)*(1-gas)*recovery*(1-cfg.BalanceOffGasReduction*weight)
 local brakeScale=1-.38*weight*(1-smooth(.45,.95,b))
 local stopping=math.rad(cfg.PitchBrakeAcceleration)*b*brakeScale
 rate+=(drive+gravity-engineDrop-stopping-(cfg.PitchDamping+cfg.BalanceDamping*weight)*rate)*dt
 local riseLimit=cfg.MaxPitchRate*(1-weight)+cfg.BalanceRiseRate*weight
 local dropLimit=cfg.MaxPitchDropRate*(1-weight)+cfg.BalanceDropRate*weight
 rate=math.clamp(rate,-math.rad(dropLimit),math.rad(riseLimit))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
function D.land(angle,rate,dt,cfg,brake)
 -- Preserve angular inertia on release. Rear brake still gives a stronger recovery.
 if angle<=math.rad(.08) and rate<=0 then return 0,0 end
 local authority=1+.8*math.clamp(brake or 0,0,1)
 local target=-math.min(cfg.ReleasePitchRate*authority,math.sqrt(2*cfg.ReleasePitchDeceleration*authority*math.deg(angle)))
 local nextRate=math.clamp(math.deg(rate),-cfg.ReleasePitchRate*authority,cfg.MaxPitchRate)
 nextRate+=math.clamp(target-nextRate,-cfg.ReleasePitchAcceleration*authority*dt,cfg.ReleasePitchAcceleration*dt)
 local nextAngle=math.min(math.rad(cfg.MaxWheelieDegrees),angle+math.rad(nextRate)*dt)
 if nextAngle<=0 then return 0,0 end
 return nextAngle,math.rad(nextRate)
end
return D
]====]
b.DriveController.Source=[====[-- Two contact raycast suspension with a server-authoritative arcade balance assist.
local RunService=game:GetService('RunService')
local Players=game:GetService('Players')
local bike=script.Parent
local cfg=require(bike.Config)
local suspension=require(bike.SuspensionConfig)
local dryMass=bike.Chassis.AssemblyMass
local dynamics=require(bike.WheelieDynamics)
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
local input={throttle=0,steer=0,brake=0,time=0}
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
local wheeliePitch=0
local pitchRate=0
local wheelieLean=0
local resetPending=false
local lastReset=-10
local loadPitch=0
local motion={0,0}
local rearArm=bike.Physics.RearArm
local function owner()
 local h=seat.Occupant
 return h and Players:GetPlayerFromCharacter(h.Parent)
end
local function finite(n) return typeof(n)=='number' and n==n and math.abs(n)<math.huge end
remote.OnServerEvent:Connect(function(player,t,s,b,w,r)
 if owner()~=player or not finite(t) or not finite(s) or not (typeof(b)=='boolean' or (finite(b) and b>=0 and b<=1)) or (w~=nil and typeof(w)~='boolean') or (r~=nil and typeof(r)~='boolean') then return end
 local now=os.clock();if now-lastRemote<0.025 then return end;lastRemote=now
 input={throttle=math.clamp(t,-1,1),steer=math.clamp(s,-1,1),brake=(typeof(b)=='boolean' and (b and 1 or 0) or b),wheelie=w==true,time=now}
 if r and now-lastReset>2 then resetPending=true;lastReset=now end
end)
seat:GetPropertyChangedSignal('Occupant'):Connect(function()
 input={throttle=0,steer=0,brake=0,time=0}
 body:SetNetworkOwner(nil)
 seat.Mount.Enabled=seat.Occupant==nil
 bike:SetAttribute('Rider',owner() and owner().UserId or 0)
end)
seat.Mount.Triggered:Connect(function(player)
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local hrp=player.Character and player.Character:FindFirstChild('HumanoidRootPart')
 if not seat.Occupant and h and h.Health>0 and hrp and (hrp.Position-seat.Position).Magnitude<12 then seat:Sit(h) end
end)
body:SetNetworkOwner(nil)
seat.Mount.Enabled=seat.Occupant==nil
bike:SetAttribute('ControllerReady',true)
RunService.PreSimulation:Connect(function(dt)
 dt=math.min(dt,0.05)
 if not body.Parent then return end
 local rider=owner()
 local active=rider~=nil and os.clock()-input.time<cfg.InputTimeout
 local throttle=active and input.throttle or 0
 local steer=active and input.steer or 0
 local brakeInput=not rider and 1 or (active and input.brake or 0)
 local braking=brakeInput>0.01
 rayParams.FilterDescendantsInstances=rider and {bike,rider.Character} or {bike}
 local mass=body.AssemblyMass
 local gravity=workspace.Gravity
 local velocity=body.AssemblyLinearVelocity
 local forward=CFrame.Angles(0,yaw,0).LookVector
 if forward.Magnitude<0.01 then forward=heading else forward=forward.Unit end
 local right=forward:Cross(Vector3.yAxis).Unit
 local speed=velocity:Dot(forward)
 local contacts=0
 local normal=Vector3.zero
 local grounded={false,false}
 for i,w in wheels do
  local a=w.ContactReference.Value
  local origin=a.WorldPosition
  local rest=w:GetAttribute('RayRest')
  local hit=workspace:Raycast(origin,Vector3.new(0,-(rest+suspension.Extension),0),rayParams)
  local force=Vector3.zero
  if hit and hit.Normal.Y>0.35 and not (i==1 and wheeliePitch>math.rad(3)) then
   contacts+=1;normal+=hit.Normal;grounded[i]=true
   local k=dryMass*gravity/(2*(i==1 and suspension.FrontSagRate or suspension.RearSagRate))
   local damping=2*math.sqrt(k*mass/2)*suspension.DampingRatio
   local compression=rest-hit.Distance
   local pointVelocity=body:GetVelocityAtPosition(origin):Dot(hit.Normal)
   local bump=math.max(compression-suspension.BumpStart,0)
   local bumpForce=k*5*bump*bump/(suspension.Travel-suspension.BumpStart)
   local lift=math.clamp(dryMass*gravity/2+k*compression+bumpForce-damping*pointVelocity,0,mass*gravity*5)
   force=hit.Normal*lift
   w:SetAttribute('Compression',math.clamp(compression,-suspension.Extension,suspension.Travel))
  else w:SetAttribute('Compression',-suspension.Extension) end
  w.Spring.Force=force
 end
 local acceleration=0
 local wheelieMode=active and input.wheelie==true
 local wheelieRequested=wheelieMode and (wheeliePitch>math.rad(3) or (throttle>0 and speed>suspension.WheelieMinSpeed and grounded[2]))
 local speedLimit=cfg.MaxSpeed
 local brakeDeceleration=wheelieMode and suspension.RoadBrakeWheelie or suspension.RoadBrakeNormal
 local roadDrag=wheelieMode and suspension.RoadDragWheelie or suspension.RoadDragNormal
 local roadCoast=wheelieMode and suspension.RoadCoastWheelie or suspension.RoadCoastNormal
 if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((speedLimit-speed)/suspension.AccelerationFadeRange,0,1)
 elseif throttle<0 then
  if speed>1 then acceleration=0
  else acceleration=-cfg.Acceleration*0.45*math.abs(throttle)*math.clamp((cfg.ReverseSpeed+speed)/5,0,1) end
 end
 local roadBrakeAmount=math.max(brakeInput,speed>1 and math.max(-throttle,0) or 0)
 if roadBrakeAmount>0.001 then
  acceleration=-math.clamp(speed*4,-brakeDeceleration,brakeDeceleration)*roadBrakeAmount
 elseif math.abs(throttle)<0.02 then
  acceleration=-math.clamp(speed*.4,-roadCoast,roadCoast)
 end
 acceleration-=speed*math.abs(speed)*roadDrag
 local sideSpeed=velocity:Dot(right)
 local lateral=math.clamp(-sideSpeed*cfg.LateralGrip,-gravity*cfg.TireFriction,gravity*cfg.TireFriction)
 traction.Force=contacts>0 and mass*(forward*acceleration+right*lateral) or Vector3.zero
 local maxSteer=math.rad(math.max(cfg.MinSteerDegrees,cfg.MaxSteerDegrees/(1+math.abs(speed)/cfg.SteeringSpeedScale)))
 local wantedRoadAngle=steer*maxSteer*(1-math.clamp(wheeliePitch/math.rad(75),0,1)*0.6)
 local wantedShaftAngle=math.clamp(math.atan(math.tan(wantedRoadAngle)/math.cos(rake)),-math.rad(36),math.rad(36))
 steeringAngle+=(wantedShaftAngle-steeringAngle)*(1-math.exp(-10*dt))
 steering.SteeringMotor.C0=steering:GetAttribute('BaseC0')*CFrame.Angles(0,-steeringAngle,0)
 local steeredWheelFrame=body.CFrame*steering.SteeringMotor.C0*fork:GetAttribute('BaseC0')*wheels[1]:GetAttribute('BaseC0')
 local steeredForward=steeredWheelFrame.LookVector
 local steerAngle=math.atan2(steeredForward:Dot(right),steeredForward:Dot(forward))
 for i,w in wheels do
  local compression=math.clamp(w:GetAttribute('Compression') or 0,-suspension.Extension,suspension.Travel)
  if i==1 then compression=math.clamp(compression,-suspension.FrontVisualExtension,suspension.FrontVisualCompression) end
  motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))
 end
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,motion[1]/math.cos(rake),0)
 local swingAngle=-math.asin(math.clamp(motion[2]/rearArm:GetAttribute('ArmLength'),-0.35,0.35))
 rearArm.SwingMotor.C0=rearArm:GetAttribute('BaseC0')*CFrame.Angles(swingAngle,0,0)
 bike:SetAttribute('FrontAxleJointError',(wheels[1].Position-(fork.CFrame*wheels[1].WheelMotor.C0*wheels[1].WheelMotor.C1:Inverse()).Position).Magnitude)
 bike:SetAttribute('FrontCompression',motion[1]);bike:SetAttribute('RearCompression',motion[2])
 bike:SetAttribute('DryMass',dryMass);bike:SetAttribute('LoadedMass',mass)
 bike:SetAttribute('SteeringShaftDegrees',math.deg(steeringAngle))
 bike:SetAttribute('FrontRoadDegrees',math.deg(steerAngle))
 local wheelbase=bike:GetAttribute('Wheelbase')
 local wheelieBlend=math.clamp(wheeliePitch/math.rad(suspension.WheelieAngle),0,1)
 local yawLimit=1.6*(1-wheelieBlend)+suspension.WheelieMaxYawRate*wheelieBlend
 local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase,-yawLimit,yawLimit) or 0
 if wheeliePitch>math.rad(7) then
  -- Airborne front wheel does not steer the contact patch; A/D shifts assisted body balance.
  local degree=math.deg(wheeliePitch)
  local fade=math.clamp((degree-100)/35,0,1)
  local gain=1-fade*fade*(3-2*fade)
  local desiredLean=-steer*math.rad(suspension.WheelieLeanDegrees)*math.clamp(math.abs(speed)/20,0,1)*gain
  local leanResponse=math.abs(desiredLean)>math.abs(wheelieLean) and suspension.WheelieLeanResponse or suspension.WheelieLeanReturn
  wheelieLean+=(desiredLean-wheelieLean)*(1-math.exp(-leanResponse*dt))
  local balanceYaw=-gravity*math.tan(wheelieLean)/math.max(math.abs(speed),12)*suspension.WheelieYawCoupling
  yawRate=grounded[2] and math.clamp(balanceYaw,-suspension.WheelieMaxYawRate,suspension.WheelieMaxYawRate) or 0
 end
 yaw-=yawRate*dt
 local targetRoll=-math.clamp(math.atan(speed*yawRate/gravity),-math.rad(cfg.MaxLeanDegrees),math.rad(cfg.MaxLeanDegrees))
 if wheeliePitch>math.rad(7) then targetRoll=wheelieLean else wheelieLean=0 end
 roll+=(targetRoll-roll)*(1-math.exp(-7*dt))
 local up=contacts>0 and normal.Unit or Vector3.yAxis
 local dir=CFrame.Angles(0,yaw,0).LookVector
 dir=(dir-up*dir:Dot(up)).Unit
 local brakeAmount=math.max(brakeInput,math.max(-throttle,0))
 if wheelieMode then
  wheeliePitch,pitchRate=dynamics.step(wheeliePitch,pitchRate,throttle,brakeAmount,grounded[2],speed,dt,suspension)
 else
  wheeliePitch,pitchRate=dynamics.land(wheeliePitch,pitchRate,dt,suspension,brakeAmount)
 end
 local transfer=contacts>0 and math.rad(math.clamp(acceleration/10,-5,3)) or 0
 loadPitch+=(transfer-loadPitch)*(1-math.exp(-5*dt))
 local pitch=wheeliePitch+loadPitch*(1-math.clamp(wheeliePitch/math.rad(12),0,1))
 -- Bank about the travel direction before raising the front: side lean remains visible at high pitch.
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(0,0,roll)*CFrame.Angles(pitch,0,0)
 bike:SetAttribute('WheelieDegrees',math.deg(wheeliePitch))
 bike:SetAttribute('BalanceAssistWeight',dynamics.balanceWeight(wheeliePitch,suspension))
 bike:SetAttribute('WheelieLeanDegrees',math.deg(roll))
 bike:SetAttribute('WheeliePitchRate',math.deg(pitchRate))
 bike:SetAttribute('WheelieMode',wheelieMode)
 bike:SetAttribute('ThrottleInput',throttle);bike:SetAttribute('BrakeInput',brakeInput)
 bike:SetAttribute('ActualPitchDegrees',math.deg(math.asin(math.clamp(body.CFrame.LookVector.Y,-1,1))))
 bike:SetAttribute('BeyondBalancePoint',wheeliePitch>math.rad(suspension.BalancePointDegrees))
 bike:SetAttribute('FrontGrounded',grounded[1]);bike:SetAttribute('RearGrounded',grounded[2])
 local fastAttitude=wheelieMode or wheeliePitch>math.rad(1) or math.abs(body.CFrame.LookVector.Y)>.10
 balance.Responsiveness=fastAttitude and suspension.WheelieBalanceResponse or cfg.BalanceResponse
 balance.MaxTorque=mass*gravity*wheelbase*(contacts>0 and suspension.WheelieTorqueFactor or 0.6)
 animationClock+=dt
 spin=(spin-speed/wheels[1]:GetAttribute('Radius')*dt)%(2*math.pi)
 if animationClock>1/25 then
  animationClock=0
  for i,w in wheels do
   local motor=w.WheelMotor
   local base=w:GetAttribute('BaseC0')
   if i==1 then motor.C0=base*CFrame.Angles(spin,0,0)
   else motor.C0=base*CFrame.Angles(spin,0,0) end
  end
  bike:SetAttribute('ForwardSpeed',speed)
  bike:SetAttribute('SpeedMph',math.floor(math.abs(speed)*.62634216+.5))
  bike:SetAttribute('SpeedKmh',math.floor(math.abs(speed)*1.008+0.5))
  bike:SetAttribute('GroundContacts',contacts)
 end
 if body.Position.Y < -80 or resetPending then
  resetPending=false
  body.CFrame=spawn+Vector3.new(0,2,0)
  body.AssemblyLinearVelocity=Vector3.zero;body.AssemblyAngularVelocity=Vector3.zero
  heading=Vector3.new(spawn.LookVector.X,0,spawn.LookVector.Z).Unit
  yaw=math.atan2(-heading.X,-heading.Z);roll=0;wheeliePitch=0;pitchRate=0;wheelieLean=0;loadPitch=0
  balance.CFrame=spawn.Rotation
 end
end)
]====]
b.RiderPose.Source=[====[-- R15 rider pose, replicated IK targets. Restores the avatar on dismount.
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
   weld.C0=CFrame.new(0,-0.75,-0.12)*weld.C0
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
  else polePoint=part.Position+forward*0.15+up*0.60+right*(sideSign*1.0) end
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
sp.YZ250_RiderPose.Source=[====[-- Evaluate the torso pose on every observer, for Motor6D and AnimationConstraint rigs.
-- Restore our previous contribution before the Animator evaluates: no cumulative rotation.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local applied={}
local throttlePose=setmetatable({}, {__mode="k"})
local function restore()
 for joint,base in applied do if joint.Parent then joint.Transform=base end end
 table.clear(applied)
end
Run.PreAnimation:Connect(restore)
Run.PreSimulation:Connect(function(dt)
 for _,player in Players:GetPlayers() do
  local c=player.Character
  local h=c and c:FindFirstChildOfClass('Humanoid')
  local seat=h and h.SeatPart
  local bike=seat and seat.Parent
  if bike and bike:GetAttribute('YZ250_RiderPoseVersion')==15 and h.RigType==Enum.HumanoidRigType.R15 then
   local function bend(part,name,angle)
    local parent=c:FindFirstChild(part);local joint=parent and parent:FindFirstChild(name)
    if joint and (joint:IsA('AnimationConstraint') or joint:IsA('Motor6D')) then
     local base=joint.Transform;applied[joint]=base
     joint.Transform=CFrame.Angles(math.rad(angle),0,0)*base
    end
   end
   local lift=math.clamp((bike:GetAttribute('WheelieDegrees') or 0)/75,0,1)
   local gas=math.clamp(bike:GetAttribute('ThrottleInput') or 0,0,1)
   local twist=(throttlePose[c] or 0)+(gas-(throttlePose[c] or 0))*(1-math.exp(-12*dt))
   throttlePose[c]=twist
   local braking=math.clamp(bike:GetAttribute('BrakeInput') or 0,0,1)
   bend('UpperTorso','Waist',-32+10*lift-4*twist+3*braking)
   bend('Head','Neck',19-8*lift)
   bend('RightHand','RightWrist',-22*twist)
   if player==Players.LocalPlayer then bike:SetAttribute('ThrottleWristDegrees',-22*twist) end
  end
 end
end)
Run.Heartbeat:Connect(function(dt)
 for _,player in Players:GetPlayers() do
  local c=player.Character;local h=c and c:FindFirstChildOfClass('Humanoid')
  local seat=h and h.SeatPart;local bike=seat and seat.Parent
  if bike and bike:GetAttribute('YZ250_RiderPoseVersion')==15 then
   for _,ik in h:GetChildren() do
    if ik:IsA('IKControl') and ik.Name:match('^YZ250_') and ik.Target and ik.EndEffector then
     -- Correct the small post-Animator torso/IK evaluation offset without changing the target on the bike.
     local error=ik.Target.WorldPosition-ik.EndEffector.Position
     local v=ik.Offset.Position+ik.Target.WorldCFrame:VectorToObjectSpace(error)*math.min(dt*3,0.15)
     if v.Magnitude>0.65 then v=v.Unit*0.65 end
     ik.Offset=CFrame.new(v)
    end
   end
  end
 end
end)
script.Destroying:Connect(restore)
]====]
b:SetAttribute('YZ250_RefinementVersion',22);return 'Refinement 22 installed'