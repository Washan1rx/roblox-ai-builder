-- Apply in Edit mode to response 19; does not publish the experience.
local b=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(b and b:GetAttribute('YZ250_ResponseVersion')==19,'Response 19 required')
local folder=game.ServerStorage:FindFirstChild('YZ250_Backups')
assert(folder,'Backup folder missing')
if not folder:FindFirstChild('YZ250_BEFORE_BIKELIFE_20') then local c=b:Clone();c.Name='YZ250_BEFORE_BIKELIFE_20';c.Parent=folder end
b.SuspensionConfig.Source=[====[return {
 FrontSagRate=0.32, RearSagRate=0.42, Travel=0.80, Extension=0.35,
 BumpStart=0.50, DampingRatio=0.82, MotionResponse=14,
 BalanceEntry=52, BalanceFullStart=65, BalanceFullEnd=87, BalanceExit=102,
 BalanceDriveReduction=.68, BalanceDamping=7, BalanceRiseRate=20, BalanceDropRate=70,
 WheelieLeanDegrees=24, WheelieLeanResponse=8, WheelieLeanReturn=6,
 WheelieYawCoupling=.45,
 MaxWheelieDegrees=180, BalancePointDegrees=72,
 PitchDriveAcceleration=200, PitchGravityAcceleration=42, PitchBrakeAcceleration=330,
 OffGasPitchAcceleration=110, ThrottlePitchExponent=1.25,
 PitchDamping=2.2, MaxPitchRate=120, MaxPitchDropRate=160,
 RoadBrakeNormal=24, RoadBrakeWheelie=14,
 RoadDragNormal=0.0011, RoadDragWheelie=0.00055,
 RoadCoastNormal=0.8, RoadCoastWheelie=0.35,
 WheelieAngle=32, WheelieMinSpeed=10, WheelieMaxSpeed=95,
 WheelieRiseResponse=3.2, WheelieLandResponse=6.5,
 WheelieSteeringFactor=0.55, WheelieMaxYawRate=0.85,
}
]====]
b.WheelieDynamics.Source=[====[-- Video-inspired balance envelope; not extracted Project Bikelife source code.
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
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))*(1-.92*weight)
 local recovery=math.clamp((math.rad(95)-angle)/math.rad(25),0,1)
 local engineDrop=math.rad(cfg.OffGasPitchAcceleration)*(1-gas)*recovery*(1-.98*weight)
 -- Feathering corrects the balance; a firm brake keeps full authority to lower the front.
 local brakeScale=1-.38*weight*(1-smooth(.45,.95,b))
 local stopping=math.rad(cfg.PitchBrakeAcceleration)*b*brakeScale
 local damping=cfg.PitchDamping+cfg.BalanceDamping*weight
 rate+=(drive+gravity-engineDrop-stopping-damping*rate)*dt
 local riseLimit=cfg.MaxPitchRate*(1-weight)+cfg.BalanceRiseRate*weight
 local dropLimit=cfg.MaxPitchDropRate*(1-weight)+cfg.BalanceDropRate*weight
 rate=math.clamp(rate,-math.rad(dropLimit),math.rad(riseLimit))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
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
 if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((speedLimit-speed)/10,0,1)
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
  motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))
 end
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,motion[1]/math.cos(rake),0)
 local swingAngle=-math.asin(math.clamp(motion[2]/rearArm:GetAttribute('ArmLength'),-0.35,0.35))
 rearArm.SwingMotor.C0=rearArm:GetAttribute('BaseC0')*CFrame.Angles(swingAngle,0,0)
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
  pitchRate=0
  wheeliePitch=math.max(0,wheeliePitch-math.rad(55)*dt)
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
 bike:SetAttribute('BeyondBalancePoint',wheeliePitch>math.rad(suspension.BalancePointDegrees))
 bike:SetAttribute('FrontGrounded',grounded[1]);bike:SetAttribute('RearGrounded',grounded[2])
 balance.MaxTorque=mass*gravity*wheelbase*(contacts>0 and 8 or 0.6)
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
b:SetAttribute('YZ250_BikelifeVersion',20)
b:SetAttribute('ReferenceVideoId','hbFqgPPoqls')
return 'Video-inspired balance and swerves 20 installed; press Play to test'
