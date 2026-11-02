-- Apply to wheelie/suspension 17, in Edit mode.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:GetAttribute('YZ250_WheelieSuspensionVersion')==17,'Version 17 required')
local folder=game.ServerStorage.YZ250_Backups
if not folder:FindFirstChild('YZ250_BEFORE_CONTROL_18') then local b=bike:Clone();b.Name='YZ250_BEFORE_CONTROL_18';b.Parent=folder end
local body=bike.Chassis;local carrier=bike.Physics.LowerFork
local axis=(body.CFrame.UpVector*math.cos(math.rad(27.7))-body.CFrame.LookVector*math.sin(math.rad(27.7))).Unit
local made=0
for _,suffix in {'-1','1'} do
 local name='F18_InnerForkTube_'..suffix
 if not bike:FindFirstChild(name) then
  local clamp=bike['H12_LOWER_FORK_CLAMP_'..suffix]
  local top=clamp.Position-axis*.8;local bottom=clamp.Position-axis*2.4
  local p=Instance.new('Part');p.Name=name;p.Shape=Enum.PartType.Cylinder
  p.Size=Vector3.new((top-bottom).Magnitude,.18,.18)
  p.CFrame=CFrame.lookAt((top+bottom)/2,top)*CFrame.Angles(0,math.pi/2,0)
  p.Material=Enum.Material.Metal;p.Color=Color3.fromRGB(188,193,202);p.Reflectance=.14
  p.CanCollide=false;p.CanTouch=false;p.CanQuery=false;p.Massless=true;p.Parent=bike
  local w=Instance.new('WeldConstraint');w.Part0=carrier;w.Part1=p;w.Parent=bike.Physics
  made+=1
 end
end
local d=bike:FindFirstChild('WheelieDynamics') or Instance.new('ModuleScript');d.Name='WheelieDynamics';d.Source=[====[-- Reduced pitch-torque model. Radians and seconds; balance point is tunable.
local D={}
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local lift=grounded and speed>=cfg.WheelieMinSpeed and math.max(throttle,0) or 0
 local torque=math.rad(cfg.PitchDriveAcceleration)*lift
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))
 local braking=math.rad(cfg.PitchBrakeAcceleration)*math.clamp(brake,0,1)
 rate+=(torque+gravity-braking-cfg.PitchDamping*rate)*dt
 rate=math.clamp(rate,-math.rad(cfg.MaxPitchRate),math.rad(cfg.MaxPitchRate))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
return D
]====];d.Parent=bike
bike.SuspensionConfig.Source=[====[return {
 FrontSagRate=0.32, RearSagRate=0.42, Travel=0.80, Extension=0.35,
 BumpStart=0.50, DampingRatio=0.82, MotionResponse=14,
 MaxWheelieDegrees=180, BalancePointDegrees=72,
 PitchDriveAcceleration=65, PitchGravityAcceleration=32, PitchBrakeAcceleration=110,
 PitchDamping=1.8, MaxPitchRate=65,
 WheelieAngle=32, WheelieMinSpeed=10, WheelieMaxSpeed=70,
 WheelieRiseResponse=3.2, WheelieLandResponse=6.5,
 WheelieSteeringFactor=0.55, WheelieMaxYawRate=0.65,
}
]====]
bike.DriveController.Source=[====[-- Two contact raycast suspension with a server-authoritative arcade balance assist.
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
 if owner()~=player or not finite(t) or not finite(s) or typeof(b)~='boolean' or (w~=nil and typeof(w)~='boolean') or (r~=nil and typeof(r)~='boolean') then return end
 local now=os.clock();if now-lastRemote<0.025 then return end;lastRemote=now
 input={throttle=math.clamp(t,-1,1),steer=math.clamp(s,-1,1),brake=b,wheelie=w==true,time=now}
 if r and now-lastReset>2 then resetPending=true;lastReset=now end
end)
seat:GetPropertyChangedSignal('Occupant'):Connect(function()
 input={throttle=0,steer=0,brake=false,time=0}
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
 local braking=(active and input.brake) or not rider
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
 local speedLimit=wheelieRequested and suspension.WheelieMaxSpeed or cfg.MaxSpeed
 if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((speedLimit-speed)/10,0,1)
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
  local gain=math.clamp((100-math.deg(wheeliePitch))/70,0,1)
  local desiredLean=-steer*math.rad(12)*math.clamp(math.abs(speed)/20,0,1)*gain
  wheelieLean+=(desiredLean-wheelieLean)*(1-math.exp(-5*dt))
  local balanceYaw=-gravity*math.tan(wheelieLean)/math.max(math.abs(speed),12)
  yawRate=grounded[2] and math.clamp(balanceYaw,-suspension.WheelieMaxYawRate,suspension.WheelieMaxYawRate) or 0
 end
 yaw-=yawRate*dt
 local targetRoll=-math.clamp(math.atan(speed*yawRate/gravity),-math.rad(cfg.MaxLeanDegrees),math.rad(cfg.MaxLeanDegrees))
 if wheeliePitch>math.rad(7) then targetRoll=wheelieLean else wheelieLean=0 end
 roll+=(targetRoll-roll)*(1-math.exp(-7*dt))
 local up=contacts>0 and normal.Unit or Vector3.yAxis
 local dir=CFrame.Angles(0,yaw,0).LookVector
 dir=(dir-up*dir:Dot(up)).Unit
 local brakeAmount=(braking and 1 or math.max(-throttle,0))
 if wheelieMode then
  wheeliePitch,pitchRate=dynamics.step(wheeliePitch,pitchRate,throttle,brakeAmount,grounded[2],speed,dt,suspension)
 else
  pitchRate=0
  wheeliePitch=math.max(0,wheeliePitch-math.rad(55)*dt)
 end
 local transfer=contacts>0 and math.rad(math.clamp(acceleration/10,-5,3)) or 0
 loadPitch+=(transfer-loadPitch)*(1-math.exp(-5*dt))
 local pitch=wheeliePitch+loadPitch*(1-math.clamp(wheeliePitch/math.rad(12),0,1))
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(pitch,0,roll)
 bike:SetAttribute('WheelieDegrees',math.deg(wheeliePitch))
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
game.StarterPlayer.StarterPlayerScripts.YZ250_DriveInput.Source=[====[local Players=game:GetService('Players')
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
Run.Heartbeat:Connect(function(dt)
 elapsed+=dt;if elapsed<.06 then return end;elapsed=0
 local h=player.Character and player.Character:FindFirstChildOfClass('Humanoid')
 local seat=h and h.SeatPart;local bike=seat and seat.Parent
 if seat~=lastSeat then mode=false;reset=false;lastSeat=seat end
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
 bike.DriveInput:FireServer(t,s,brake,mode,reset);reset=false
 label.Text=('%d км/ч  •  Вилли: %s  •  Угол: %.0f°\nF — режим  •  W — газ  •  S / Shift — тормоз  •  A/D — баланс\nПробел — слезть  •  R — вернуть мотоцикл'):format(bike:GetAttribute('SpeedKmh') or 0,mode and 'ВКЛ' or 'ВЫКЛ',bike:GetAttribute('WheelieDegrees') or 0)
end)
]====]
bike.DriverSeat.Mount.Enabled=bike.DriverSeat.Occupant==nil
bike:SetAttribute('YZ250_WheelieControlVersion',18)
return game.HttpService:JSONEncode({installed=true,inner_tubes_added=made,max_angle=180})
