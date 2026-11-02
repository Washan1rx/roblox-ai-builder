local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_ChainDirectionVersion')==27,'Version 27 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local backups=game.ServerStorage.YZ250_Backups
if not backups:FindFirstChild('YZ250_BEFORE_STABLE_RIDE_28') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_STABLE_RIDE_28';clone.Parent=backups
end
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
local wheelSpin={0,0}
local wheelOmega={0,0}
local rearDriveLoad=0
local chainTravel=0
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
 local desiredLoad=math.max(throttle,0)*(1-brakeInput)*math.clamp(wheeliePitch/math.rad(30),0,1)
 rearDriveLoad+=(desiredLoad-rearDriveLoad)*(1-math.exp(-suspension.RearDriveLoadResponse*dt))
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
   local dampingRatio=wheeliePitch<math.rad(3) and .98 or suspension.DampingRatio
   local damping=2*math.sqrt(k*mass/2)*dampingRatio
   local compression=rest-hit.Distance
   local pointVelocity=body:GetVelocityAtPosition(origin):Dot(hit.Normal)
   local rearBlend=i==2 and math.clamp((math.deg(wheeliePitch)-3)/15,0,1) or 0
   local bumpStart=i==2 and suspension.RearBumpStart or suspension.BumpStart
   local maxTravel=i==2 and suspension.RearTravel or suspension.Travel
   local bump=math.max(compression-bumpStart,0)
   local bumpForce=k*5*bump*bump/(maxTravel-bumpStart)
   -- Transfer support to the rear as the front lifts, instead of collapsing the spring.
   local preload=dryMass*gravity/2+rearBlend*(mass*gravity-dryMass*gravity/2-k*suspension.RearWheelieSag)
   -- Rear drive load changes the actual spring equilibrium, not just the mesh position.
   local driveLoad=i==2 and k*suspension.RearDriveSquat*rearDriveLoad or 0
   local lift=math.clamp(preload+k*compression+bumpForce-damping*pointVelocity-driveLoad,0,mass*gravity*5)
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
  if i==1 then
   if not grounded[1] then compression=0 end
   local change=(compression-motion[i])*(1-math.exp(-suspension.FrontMotionResponse*dt))
   motion[i]+=math.clamp(change,-suspension.FrontMotionSpeed*dt,suspension.FrontMotionSpeed*dt)
  else
   compression=math.min(compression,suspension.RearTravel)
   local change=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))
   motion[i]+=math.clamp(change,-suspension.RearVisualSpeed*dt,suspension.RearVisualSpeed*dt)
  end
 end
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,motion[1]/math.cos(rake),0)
 local axleBase=wheels[2]:GetAttribute('BaseC0').Position
 local armLength=rearArm:GetAttribute('ArmLength')
 local swingAngle=math.asin(math.clamp(axleBase.Y/armLength,-1,1))-math.asin(math.clamp((axleBase.Y+motion[2])/armLength,-1,1))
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
 local transfer=contacts>0 and math.rad(math.clamp(acceleration/25,-2,1.2)) or 0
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
 -- Front is free-running in the air; only the rear is coupled to the engine/brake.
 for i,w in wheels do
  local radius=w:GetAttribute('Radius')
  local rolling=speed/radius
  if grounded[i] then
   local response=i==1 and suspension.FrontContactResponse or suspension.RearContactResponse
   wheelOmega[i]+=(rolling-wheelOmega[i])*(1-math.exp(-response*dt))
  elseif i==1 then
   local magnitude=math.max(0,math.abs(wheelOmega[i])*math.exp(-suspension.FrontBearingDrag*dt)-suspension.FrontBearingFriction*dt)
   wheelOmega[i]=math.sign(wheelOmega[i])*magnitude
  else
   wheelOmega[i]+=(math.max(throttle,0)*suspension.RearAirDrive-wheelOmega[i]*suspension.RearAirDrag)*dt
   wheelOmega[i]*=math.exp(-brakeInput*suspension.RearBrakeDrag*dt)
  end
  wheelSpin[i]=(wheelSpin[i]-wheelOmega[i]*dt)%(2*math.pi)
  -- Spin is rendered locally; rotating C0 here makes the physics assembly/network pose jitter.
  w.WheelMotor.C0=w:GetAttribute('BaseC0')
 end
 bike:SetAttribute('FrontWheelOmega',wheelOmega[1]);bike:SetAttribute('RearWheelOmega',wheelOmega[2])
 chainTravel-=wheelOmega[2]*.54*dt
 bike:SetAttribute('ChainTravel',chainTravel)
 bike:SetAttribute('RearSwingDegrees',math.deg(swingAngle))
 bike:SetAttribute('RearAxleHeight',motion[2])
 bike:SetAttribute('RearDriveLoad',rearDriveLoad)
 animationClock+=dt
 if animationClock>1/25 then
  animationClock=0
  bike:SetAttribute('ForwardSpeed',speed)
  bike:SetAttribute('SpeedMph',math.floor(math.abs(speed)*.62634216+.5))
  bike:SetAttribute('SpeedKmh',math.floor(math.abs(speed)*1.008+0.5))
  bike:SetAttribute('GroundContacts',contacts)
 end
 if body.Position.Y < -80 or resetPending then
  resetPending=false
  wheelSpin={0,0};wheelOmega={0,0};rearDriveLoad=0;chainTravel=0
  body.CFrame=spawn+Vector3.new(0,2,0)
  body.AssemblyLinearVelocity=Vector3.zero;body.AssemblyAngularVelocity=Vector3.zero
  heading=Vector3.new(spawn.LookVector.X,0,spawn.LookVector.Z).Unit
  yaw=math.atan2(-heading.X,-heading.Z);roll=0;wheeliePitch=0;pitchRate=0;wheelieLean=0;loadPitch=0
  balance.CFrame=spawn.Rotation
 end
end)
]====]
local s=sp:FindFirstChild('YZ250_StableCamera') or Instance.new('LocalScript');s.Name='YZ250_StableCamera';s.Source=[====[-- A world-upright camera subject follows travel, not the seat's pitch/roll or suspension.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local target,bike,oldSubject,oldType,oldCamera
local groundY,position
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
 target:Destroy();target=nil;bike=nil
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
 target.CFrame=CFrame.new(position)
 camera.CameraSubject=target
 bike:SetAttribute('CameraTargetY28',position.Y)
end)
script.Destroying:Connect(function() connection:Disconnect();release() end)
]====];s.Parent=sp
local s=sp:FindFirstChild('YZ250_SmoothWheels') or Instance.new('LocalScript');s.Name='YZ250_SmoothWheels';s.Source=[====[-- Cosmetic wheel rotation stays out of server C0/physics and is continuous on every client.
local Run=game:GetService('RunService')
local states={}
Run.PreSimulation:Connect(function(dt)
 for _,b in workspace:GetChildren() do
  if b:IsA('Model') and b:GetAttribute('YZ250_StableRideVersion')==28 and b:FindFirstChild('Physics') then
   local state=states[b]
   if not state then state={angle={0,0}};states[b]=state end
   for i,name in {'Front','Rear'} do
    local w=b.Physics:FindFirstChild(name)
    local motor=w and w:FindFirstChild('WheelMotor')
    if motor then
     local omega=b:GetAttribute(name..'WheelOmega') or 0
     state.angle[i]=(state.angle[i]-omega*math.min(dt,.1))%(2*math.pi)
     motor.Transform=CFrame.Angles(state.angle[i],0,0)
    end
   end
  end
 end
 for b in states do if not b.Parent then states[b]=nil end end
end)
]====];s.Parent=sp
b:SetAttribute('YZ250_StableRideVersion',28);return 'Stable ride 28 installed'