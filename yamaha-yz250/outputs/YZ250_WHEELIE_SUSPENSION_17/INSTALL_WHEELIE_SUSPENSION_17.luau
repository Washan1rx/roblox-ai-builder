-- Apply to the existing steering 16 in Studio Command Bar, Edit mode.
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
local cfg=Instance.new('ModuleScript');cfg.Name='SuspensionConfig';cfg.Source=[====[return {
 FrontSagRate=0.32, RearSagRate=0.42, Travel=0.80, Extension=0.35,
 BumpStart=0.50, DampingRatio=0.82, MotionResponse=14,
 WheelieAngle=32, WheelieMinSpeed=10, WheelieMaxSpeed=70,
 WheelieRiseResponse=3.2, WheelieLandResponse=6.5,
 WheelieSteeringFactor=0.55, WheelieMaxYawRate=0.65,
}
]====];cfg.Parent=bike
bike.DriveController.Source=[====[-- Two contact raycast suspension with a server-authoritative arcade balance assist.
local RunService=game:GetService('RunService')
local Players=game:GetService('Players')
local bike=script.Parent
local cfg=require(bike.Config)
local suspension=require(bike.SuspensionConfig)
local dryMass=bike.Chassis.AssemblyMass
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
local loadPitch=0
local motion={0,0}
local rearArm=bike.Physics.RearArm
local function owner()
 local h=seat.Occupant
 return h and Players:GetPlayerFromCharacter(h.Parent)
end
local function finite(n) return typeof(n)=='number' and n==n and math.abs(n)<math.huge end
remote.OnServerEvent:Connect(function(player,t,s,b,w)
 if owner()~=player or not finite(t) or not finite(s) or typeof(b)~='boolean' or (w~=nil and typeof(w)~='boolean') then return end
 local now=os.clock();if now-lastRemote<0.025 then return end;lastRemote=now
 input={throttle=math.clamp(t,-1,1),steer=math.clamp(s,-1,1),brake=b,wheelie=w==true,time=now}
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
 local wheelieRequested=active and input.wheelie and throttle>0 and not braking and speed>suspension.WheelieMinSpeed and grounded[2]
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
 local wantedRoadAngle=steer*maxSteer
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
 local yawRate=contacts>0 and math.clamp(speed*math.tan(steerAngle)/wheelbase*(1-wheelieBlend*(1-suspension.WheelieSteeringFactor)),-yawLimit,yawLimit) or 0
 yaw-=yawRate*dt
 local targetRoll=-math.clamp(math.atan(speed*yawRate/gravity),-math.rad(cfg.MaxLeanDegrees),math.rad(cfg.MaxLeanDegrees))
 targetRoll*=1-wheelieBlend*0.55
 roll+=(targetRoll-roll)*(1-math.exp(-7*dt))
 local up=contacts>0 and normal.Unit or Vector3.yAxis
 local dir=CFrame.Angles(0,yaw,0).LookVector
 dir=(dir-up*dir:Dot(up)).Unit
 local safePitch=math.deg(math.asin(math.clamp(body.CFrame.LookVector.Y,-1,1)))<47
 local desiredWheelie=(wheelieRequested and safePitch) and math.rad(suspension.WheelieAngle) or 0
 local pitchResponse=desiredWheelie>0 and suspension.WheelieRiseResponse or suspension.WheelieLandResponse
 wheeliePitch+=(desiredWheelie-wheeliePitch)*(1-math.exp(-pitchResponse*dt))
 local transfer=contacts>0 and math.rad(math.clamp(acceleration/10,-5,3)) or 0
 loadPitch+=(transfer-loadPitch)*(1-math.exp(-5*dt))
 local pitch=wheeliePitch+loadPitch*(1-math.clamp(wheeliePitch/math.rad(suspension.WheelieAngle),0,1))
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(pitch,0,roll)
 bike:SetAttribute('WheelieDegrees',math.deg(wheeliePitch))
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
 if body.Position.Y < -80 then
  body.CFrame=spawn+Vector3.new(0,2,0)
  body.AssemblyLinearVelocity=Vector3.zero;body.AssemblyAngularVelocity=Vector3.zero
  heading=Vector3.new(spawn.LookVector.X,0,spawn.LookVector.Z).Unit
  yaw=math.atan2(-heading.X,-heading.Z);roll=0;wheeliePitch=0;loadPitch=0
 end
end)
]====]
local scripts=game.StarterPlayer.StarterPlayerScripts
scripts.YZ250_DriveInput.Source=[====[local Players=game:GetService('Players')
local UIS=game:GetService('UserInputService')
local Run=game:GetService('RunService')
local player=Players.LocalPlayer
local gui=Instance.new('ScreenGui');gui.Name='YZ250_DriveHUD';gui.ResetOnSpawn=false;gui.Parent=player:WaitForChild('PlayerGui')
local label=Instance.new('TextLabel');label.Size=UDim2.fromOffset(520,78);label.Position=UDim2.new(0.5,-260,1,-90)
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
 local wheelie=not UIS:GetFocusedTextBox() and UIS:IsKeyDown(Enum.KeyCode.F)
 bike.DriveInput:FireServer(throttle,steer,brake,wheelie)
 label.Text=('%d км/ч  •  W/S — газ/тормоз  •  A/D — руль\nShift — тормоз  •  F + W — вилли  •  Пробел — слезть'):format(bike:GetAttribute('SpeedKmh') or 0)
end)
]====]
local visual=Instance.new('LocalScript');visual.Name='YZ250_ShockVisual';visual.Source=[====[-- Morph only the original rear coil and piston. Physics works independently of EditableMesh.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local AssetService=game:GetService('AssetService')
local bike=workspace:WaitForChild('YZ250_DRIVE_14')
local frame=bike:WaitForChild('Frame')
local lower=bike.Physics:WaitForChild('RearArm')
local editor,backup
local ok,err=pcall(function()
 editor=AssetService:CreateEditableMeshAsync(Content.fromUri(frame.MeshId))
 assert(editor,'Editable mesh memory budget exhausted')
 local parents,points,keys={},{},{}
 local function root(k)
  while parents[k]~=k do parents[k]=parents[parents[k]];k=parents[k] end
  return k
 end
 for _,id in editor:GetVertices() do
  local v=editor:GetPosition(id)
  local k=string.format('%.4f,%.4f,%.4f',v.X,v.Y,v.Z)
  keys[id]=k;points[k]=v;parents[k]=k
 end
 for _,face in editor:GetFaces() do
  local ids=editor:GetFaceVertices(face);local a=root(keys[ids[1]])
  for i=2,#ids do parents[root(keys[ids[i]])]=a end
 end
 local groups={}
 for k,v in points do
  local r=root(k);local g=groups[r]
  if not g then g={count=0,lo=v,hi=v};groups[r]=g end
  g.count+=1;g.lo=g.lo:Min(v);g.hi=g.hi:Max(v)
 end
 local coil,shaft
 for r,g in groups do
  local mid=(g.lo+g.hi)/2
  if g.count==357 and (mid-Vector3.new(-3.75057,-11.15477,.08565)).Magnitude<.1 then coil=r end
  if g.count==16 and (mid-Vector3.new(-3.25063,-10.67867,.08392)).Magnitude<.1 then shaft=r end
 end
 assert(coil,'Original coil component could not be identified')
 local scale=frame.Size/frame.MeshSize
 local topRaw=frame:GetAttribute('ShockTopRaw')
 local bottomRaw=frame:GetAttribute('ShockBottomRaw')
 local axis=bottomRaw-topRaw
 local selected={}
 for id,k in keys do
  local r=root(k)
  if r==coil or r==shaft then
   local v=editor:GetPosition(id)
   selected[id]={rest=v,weight=r==shaft and 1 or math.clamp((v-topRaw):Dot(axis)/axis:Dot(axis),0,1)}
  end
 end
 local temp=AssetService:CreateMeshPartAsync(Content.fromObject(editor))
 backup=frame:Clone()
 local size,cf,texture=frame.Size,frame.CFrame,frame.TextureID
 frame:ApplyMesh(temp);frame.Size=size;frame.CFrame=cf;frame.TextureID=texture;temp:Destroy()
 bike:SetAttribute('ShockMeshStatus','Active')
 local elapsed=0
 Run.Heartbeat:Connect(function(dt)
  elapsed+=dt;if elapsed<1/25 then return end;elapsed=0
  if not frame.Parent or not lower.Parent then return end
  local bottomWorld=lower:FindFirstChild('ShockBottom').WorldPosition
  local newBottom=frame.CFrame:PointToObjectSpace(bottomWorld)/scale
  local delta=newBottom-bottomRaw
  for id,p in selected do editor:SetPosition(id,p.rest+delta*p.weight) end
  bike:SetAttribute('ShockCoilLength',((bottomRaw-topRaw+delta)*scale).Magnitude)
 end)
end)
if not ok then
 bike:SetAttribute('ShockMeshStatus','Unavailable: '..tostring(err))
 if editor then editor:Destroy() end
 warn('YZ250: rear shock visual unavailable; suspension physics remains active: '..tostring(err))
end
script.Destroying:Connect(function()
 if backup then if frame.Parent then frame:ApplyMesh(backup) end;backup:Destroy() end
 if editor then editor:Destroy() end
end)
]====];visual.Parent=scripts
bike:SetAttribute('YZ250_WheelieSuspensionVersion',17)
for _,p in original do p.Anchored=false end;arm.Anchored=false
return 'Wheelie and weight-dependent suspension 17 installed'
