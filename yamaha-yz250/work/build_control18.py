import pathlib
out=pathlib.Path('outputs/YZ250_WHEELIE_CONTROL_18')
base=pathlib.Path('outputs/YZ250_WHEELIE_SUSPENSION_17/Controller.server.luau').read_text(encoding='utf-8')
cfg=pathlib.Path('outputs/YZ250_WHEELIE_SUSPENSION_17/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace(' WheelieAngle=32,', ''' MaxWheelieDegrees=180, BalancePointDegrees=72,
 PitchDriveAcceleration=65, PitchGravityAcceleration=32, PitchBrakeAcceleration=110,
 PitchDamping=1.8, MaxPitchRate=65,
 WheelieAngle=32,''')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
base=base.replace('local dryMass=bike.Chassis.AssemblyMass','local dryMass=bike.Chassis.AssemblyMass\nlocal dynamics=require(bike.WheelieDynamics)')
base=base.replace('local wheeliePitch=0','local wheeliePitch=0\nlocal pitchRate=0\nlocal wheelieLean=0\nlocal resetPending=false\nlocal lastReset=-10')
base=base.replace('function(player,t,s,b,w)','function(player,t,s,b,w,r)')
base=base.replace("(w~=nil and typeof(w)~='boolean')", "(w~=nil and typeof(w)~='boolean') or (r~=nil and typeof(r)~='boolean')")
base=base.replace('brake=b,wheelie=w==true,time=now}', 'brake=b,wheelie=w==true,time=now}\n if r and now-lastReset>2 then resetPending=true;lastReset=now end')
base=base.replace(" bike:SetAttribute('Rider',owner() and owner().UserId or 0)"," seat.Mount.Enabled=seat.Occupant==nil\n bike:SetAttribute('Rider',owner() and owner().UserId or 0)")
base=base.replace("bike:SetAttribute('ControllerReady',true)","seat.Mount.Enabled=seat.Occupant==nil\nbike:SetAttribute('ControllerReady',true)")
base=base.replace(" local forward=Vector3.new(body.CFrame.LookVector.X,0,body.CFrame.LookVector.Z)"," local forward=CFrame.Angles(0,yaw,0).LookVector")
base=base.replace(' local wheelieRequested=active and input.wheelie and throttle>0 and not braking and speed>suspension.WheelieMinSpeed and grounded[2]', ''' local wheelieMode=active and input.wheelie==true
 local wheelieRequested=wheelieMode and (wheeliePitch>math.rad(3) or (throttle>0 and speed>suspension.WheelieMinSpeed and grounded[2]))''')
base=base.replace(' local wantedRoadAngle=steer*maxSteer',' local wantedRoadAngle=steer*maxSteer*(1-math.clamp(wheeliePitch/math.rad(75),0,1)*0.6)')
base=base.replace(' local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase*(1-wheelieBlend*(1-suspension.WheelieSteeringFactor)),-yawLimit,yawLimit) or 0', ''' local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase,-yawLimit,yawLimit) or 0
 if wheeliePitch>math.rad(7) then
  -- Airborne front wheel does not steer the contact patch; A/D shifts assisted body balance.
  local gain=math.clamp((100-math.deg(wheeliePitch))/70,0,1)
  local desiredLean=-steer*math.rad(12)*math.clamp(math.abs(speed)/20,0,1)*gain
  wheelieLean+=(desiredLean-wheelieLean)*(1-math.exp(-5*dt))
  local balanceYaw=-gravity*math.tan(wheelieLean)/math.max(math.abs(speed),12)
  yawRate=grounded[2] and math.clamp(balanceYaw,-suspension.WheelieMaxYawRate,suspension.WheelieMaxYawRate) or 0
 end''')
base=base.replace(' targetRoll*=1-wheelieBlend*0.55',' if wheeliePitch>math.rad(7) then targetRoll=wheelieLean else wheelieLean=0 end')
start=base.index(' local safePitch=')
end=base.index(" bike:SetAttribute('FrontGrounded'",start)
base=base[:start]+''' local brakeAmount=(braking and 1 or math.max(-throttle,0))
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
''' +base[end:]
base=base.replace(' if body.Position.Y < -80 then',' if body.Position.Y < -80 or resetPending then\n  resetPending=false')
base=base.replace('roll=0;wheeliePitch=0;loadPitch=0','roll=0;wheeliePitch=0;pitchRate=0;wheelieLean=0;loadPitch=0\n  balance.CFrame=spawn.Rotation')
(out/'Controller.server.luau').write_text(base,encoding='utf-8')
client=(out/'Input.client.luau').read_text(encoding='utf-8')
dynamics=(out/'WheelieDynamics.luau').read_text(encoding='utf-8')
installer='''-- Apply to wheelie/suspension 17, in Edit mode.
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
local d=bike:FindFirstChild('WheelieDynamics') or Instance.new('ModuleScript');d.Name='WheelieDynamics';d.Source=[====[DYNAMICS]====];d.Parent=bike
bike.SuspensionConfig.Source=[====[CONFIG]====]
bike.DriveController.Source=[====[SERVER]====]
game.StarterPlayer.StarterPlayerScripts.YZ250_DriveInput.Source=[====[CLIENT]====]
bike.DriverSeat.Mount.Enabled=bike.DriverSeat.Occupant==nil
bike:SetAttribute('YZ250_WheelieControlVersion',18)
return game.HttpService:JSONEncode({installed=true,inner_tubes_added=made,max_angle=180})
'''
for marker,text in [('DYNAMICS',dynamics),('CONFIG',cfg),('SERVER',base),('CLIENT',client)]:
 assert ']====]' not in text
 installer=installer.replace(marker,text)
(out/'INSTALL_CONTROL_18.luau').write_text(installer,encoding='utf-8')
print('Control 18 installer prepared')
