import pathlib
out=pathlib.Path('outputs/YZ250_WHEELIE_SUSPENSION_17')
base=pathlib.Path('outputs/YZ250_STEERING_16/Controller.server.luau').read_text(encoding='utf-8')
base=base.replace('local cfg=require(bike.Config)','local cfg=require(bike.Config)\nlocal suspension=require(bike.SuspensionConfig)\nlocal dryMass=bike.Chassis.AssemblyMass')
base=base.replace('local lastRemote=0','local lastRemote=0\nlocal wheeliePitch=0\nlocal loadPitch=0\nlocal motion={0,0}\nlocal rearArm=bike.Physics.RearArm')
base=base.replace('function(player,t,s,b)','function(player,t,s,b,w)')
base=base.replace("typeof(b)~='boolean'", "typeof(b)~='boolean' or (w~=nil and typeof(w)~='boolean')")
base=base.replace('brake=b,time=now','brake=b,wheelie=w==true,time=now')
base=base.replace(' local normal=Vector3.zero',' local normal=Vector3.zero\n local grounded={false,false}')
base=base.replace(' for _,w in wheels do',' for i,w in wheels do')
base=base.replace('rest+cfg.SuspensionTravel','rest+suspension.Extension')
base=base.replace('if hit and hit.Normal.Y>0.35 then','if hit and hit.Normal.Y>0.35 and not (i==1 and wheeliePitch>math.rad(3)) then')
base=base.replace('contacts+=1;normal+=hit.Normal','contacts+=1;normal+=hit.Normal;grounded[i]=true')
base=base.replace('local k=mass*gravity/(2*cfg.SuspensionSag)','local k=dryMass*gravity/(2*(i==1 and suspension.FrontSagRate or suspension.RearSagRate))')
base=base.replace('cfg.SuspensionDamping','suspension.DampingRatio')
base=base.replace('local lift=math.clamp(mass*gravity/2+k*compression-damping*pointVelocity,0,mass*gravity*2.5)', '''local bump=math.max(compression-suspension.BumpStart,0)
   local bumpForce=k*5*bump*bump/(suspension.Travel-suspension.BumpStart)
   local lift=math.clamp(dryMass*gravity/2+k*compression+bumpForce-damping*pointVelocity,0,mass*gravity*5)''')
base=base.replace("math.clamp(compression,-cfg.SuspensionTravel,cfg.SuspensionTravel)","math.clamp(compression,-suspension.Extension,suspension.Travel)")
base=base.replace("w:SetAttribute('Compression',-cfg.SuspensionTravel)","w:SetAttribute('Compression',-suspension.Extension)")
base=base.replace(' if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((cfg.MaxSpeed-speed)/10,0,1)', ''' local wheelieRequested=active and input.wheelie and throttle>0 and not braking and speed>suspension.WheelieMinSpeed and grounded[2]
 local speedLimit=wheelieRequested and suspension.WheelieMaxSpeed or cfg.MaxSpeed
 if throttle>0 then acceleration=cfg.Acceleration*throttle*math.clamp((speedLimit-speed)/10,0,1)''')
base=base.replace(" fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,math.clamp(wheels[1]:GetAttribute('Compression') or 0,-0.18,0.18),0)",''' for i,w in wheels do
  local compression=math.clamp(w:GetAttribute('Compression') or 0,-suspension.Extension,suspension.Travel)
  motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))
 end
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,motion[1]/math.cos(rake),0)
 local swingAngle=-math.asin(math.clamp(motion[2]/rearArm:GetAttribute('ArmLength'),-0.35,0.35))
 rearArm.SwingMotor.C0=rearArm:GetAttribute('BaseC0')*CFrame.Angles(swingAngle,0,0)
 bike:SetAttribute('FrontCompression',motion[1]);bike:SetAttribute('RearCompression',motion[2])
 bike:SetAttribute('DryMass',dryMass);bike:SetAttribute('LoadedMass',mass)''')
base=base.replace(' local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase,-1.6,1.6) or 0', ''' local wheelieBlend=math.clamp(wheeliePitch/math.rad(suspension.WheelieAngle),0,1)
 local yawLimit=1.6*(1-wheelieBlend)+suspension.WheelieMaxYawRate*wheelieBlend
 local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase*(1-wheelieBlend*(1-suspension.WheelieSteeringFactor)),-yawLimit,yawLimit) or 0''')
base=base.replace(' roll+=(targetRoll-roll)', ' targetRoll*=1-wheelieBlend*0.55\n roll+=(targetRoll-roll)')
base=base.replace(' balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(0,0,roll)', ''' local safePitch=math.deg(math.asin(math.clamp(body.CFrame.LookVector.Y,-1,1)))<47
 local desiredWheelie=(wheelieRequested and safePitch) and math.rad(suspension.WheelieAngle) or 0
 local pitchResponse=desiredWheelie>0 and suspension.WheelieRiseResponse or suspension.WheelieLandResponse
 wheeliePitch+=(desiredWheelie-wheeliePitch)*(1-math.exp(-pitchResponse*dt))
 local transfer=contacts>0 and math.rad(math.clamp(acceleration/10,-5,3)) or 0
 loadPitch+=(transfer-loadPitch)*(1-math.exp(-5*dt))
 local pitch=wheeliePitch+loadPitch*(1-math.clamp(wheeliePitch/math.rad(suspension.WheelieAngle),0,1))
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(pitch,0,roll)
 bike:SetAttribute('WheelieDegrees',math.deg(wheeliePitch))
 bike:SetAttribute('FrontGrounded',grounded[1]);bike:SetAttribute('RearGrounded',grounded[2])''')
base=base.replace("else motor.C0=base*CFrame.new(0,math.clamp(w:GetAttribute('Compression') or 0,-0.18,0.18),0)*CFrame.Angles(spin,0,0) end", "else motor.C0=base*CFrame.Angles(spin,0,0) end")
base=base.replace('yaw=math.atan2(-heading.X,-heading.Z);roll=0','yaw=math.atan2(-heading.X,-heading.Z);roll=0;wheeliePitch=0;loadPitch=0')
assert 'cfg.SuspensionSag' not in base and 'cfg.SuspensionTravel' not in base
(out/'Controller.server.luau').write_text(base,encoding='utf-8')
client=pathlib.Path('outputs/YZ250_DRIVE_14/Input.client.luau').read_text(encoding='utf-8')
client=client.replace('430,62','520,78').replace('0.5,-215','0.5,-260')
client=client.replace('bike.DriveInput:FireServer(throttle,steer,brake)',"local wheelie=not UIS:GetFocusedTextBox() and UIS:IsKeyDown(Enum.KeyCode.F)\n bike.DriveInput:FireServer(throttle,steer,brake,wheelie)")
client=client.replace('Shift — тормоз  •  Пробел — слезть','Shift — тормоз  •  F + W — вилли  •  Пробел — слезть')
(out/'Input.client.luau').write_text(client,encoding='utf-8')
config=(out/'SuspensionConfig.luau').read_text(encoding='utf-8')
shock=(out/'ShockVisual.client.luau').read_text(encoding='utf-8')
install='''-- Apply to the existing steering 16 in Studio Command Bar, Edit mode.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:GetAttribute('YZ250_SteeringVersion')==16,'Steering 16 required')
assert(not bike.Physics:FindFirstChild('RearArm'),'Suspension 17 already installed')
local backup=bike:Clone();backup.Name='YZ250_BEFORE_WHEELIE_SUSPENSION_17';backup.Parent=game.ServerStorage.YZ250_Backups
local body=bike.Chassis;local physics=bike.Physics
local original={};for _,p in bike:GetDescendants() do if p:IsA('BasePart') then table.insert(original,p);p.Anchored=true end end
local pivot=Vector3.new(-73.7677,2.55,87.55849)
-- Use the current chassis transform to support moving/rotating the model before installation.
local ref=CFrame.fromMatrix(Vector3.new(-74.586685,3.144584,87.558487),Vector3.new(0,0,-1),Vector3.yAxis,Vector3.xAxis)
pivot=body.CFrame:PointToWorldSpace(ref:PointToObjectSpace(pivot))
local arm=Instance.new('Part');arm.Name='RearArm';arm.Size=Vector3.new(.15,.15,.15);arm.CFrame=CFrame.new(pivot)*body.CFrame.Rotation
arm.Transparency=1;arm.Anchored=true;arm.Massless=true;arm.CanCollide=false;arm.CanTouch=false;arm.CanQuery=false;arm.Parent=physics
local motor=Instance.new('Motor6D');motor.Name='SwingMotor';motor.Part0=body;motor.Part1=arm;motor.C0=body.CFrame:ToObjectSpace(arm.CFrame);motor.Parent=arm;arm:SetAttribute('BaseC0',motor.C0)
arm:SetAttribute('ArmLength',(physics.Rear.Position-pivot).Magnitude)
local function reattach(p)
 for _,w in bike:GetDescendants() do if w:IsA('WeldConstraint') and (w.Part0==p or w.Part1==p) then w:Destroy() end end
 local w=Instance.new('WeldConstraint');w.Part0=arm;w.Part1=p;w.Parent=physics
end
for _,p in original do
 local n=p.Name
 if n=='Swingarm' or n:match('^R09_Axle_adjuster') or n:match('^R09_Rear_') or n:match('^R09_SWINGARM_HOSE_CLIP_') or (n:match('^D05_REAR_') and (n:find('AXLE') or n:find('COLLAR'))) then reattach(p) end
end
local rear=physics.Rear;rear.WheelMotor.Part0=arm;rear.WheelMotor.C0=arm.CFrame:ToObjectSpace(rear.CFrame);rear:SetAttribute('BaseC0',rear.WheelMotor.C0)
reattach(physics.RearWheelCollision)
physics.FrontWheelCollision.CanCollide=false;physics.RearWheelCollision.CanCollide=false
local frame=bike.Frame
local topRaw=Vector3.new(-9.8,-1,.084);local bottomRaw=Vector3.new(1.8,-21.5,.084)
frame:SetAttribute('ShockTopRaw',topRaw);frame:SetAttribute('ShockBottomRaw',bottomRaw)
local bottom=Instance.new('Attachment');bottom.Name='ShockBottom';bottom.Parent=arm
bottom.WorldPosition=frame.CFrame:PointToWorldSpace(bottomRaw*(frame.Size/frame.MeshSize))
local cfg=Instance.new('ModuleScript');cfg.Name='SuspensionConfig';cfg.Source=[====[SUSPENSION_SOURCE]====];cfg.Parent=bike
bike.DriveController.Source=[====[CONTROLLER_SOURCE]====]
local scripts=game.StarterPlayer.StarterPlayerScripts
scripts.YZ250_DriveInput.Source=[====[INPUT_SOURCE]====]
local visual=Instance.new('LocalScript');visual.Name='YZ250_ShockVisual';visual.Source=[====[SHOCK_SOURCE]====];visual.Parent=scripts
bike:SetAttribute('YZ250_WheelieSuspensionVersion',17)
for _,p in original do p.Anchored=false end;arm.Anchored=false
return 'Wheelie and weight-dependent suspension 17 installed'
'''
for marker,text in [('SUSPENSION_SOURCE',config),('CONTROLLER_SOURCE',base),('INPUT_SOURCE',client),('SHOCK_SOURCE',shock)]:
 assert ']====]' not in text
 install=install.replace(marker,text)
(out/'INSTALL_WHEELIE_SUSPENSION_17.luau').write_text(install,encoding='utf-8')
print('Wheelie and suspension installer built')
