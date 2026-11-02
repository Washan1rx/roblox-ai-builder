import pathlib
out=pathlib.Path('outputs/YZ250_STEERING_16')
base=pathlib.Path('outputs/YZ250_DRIVE_14/Controller.server.luau').read_text(encoding='utf-8')
base=base.replace("local animationClock=0", "local animationClock=0\nlocal steering=bike.Physics.Steering\nlocal fork=bike.Physics.LowerFork\nlocal steeringAngle=0\nlocal rake=math.rad(bike:GetAttribute('SteeringRakeDegrees'))")
base=base.replace(' local steerAngle=steer*maxSteer', ''' local wantedRoadAngle=steer*maxSteer
 local wantedShaftAngle=math.clamp(math.atan(math.tan(wantedRoadAngle)/math.cos(rake)),-math.rad(36),math.rad(36))
 steeringAngle+=(wantedShaftAngle-steeringAngle)*(1-math.exp(-10*dt))
 steering.SteeringMotor.C0=steering:GetAttribute('BaseC0')*CFrame.Angles(0,-steeringAngle,0)
 local steeredWheelFrame=body.CFrame*steering.SteeringMotor.C0*fork:GetAttribute('BaseC0')*wheels[1]:GetAttribute('BaseC0')
 local steeredForward=steeredWheelFrame.LookVector
 local steerAngle=math.atan2(steeredForward:Dot(right),steeredForward:Dot(forward))
 fork.ForkMotor.C0=fork:GetAttribute('BaseC0')*CFrame.new(0,math.clamp(wheels[1]:GetAttribute('Compression') or 0,-0.18,0.18),0)
 bike:SetAttribute('SteeringShaftDegrees',math.deg(steeringAngle))
 bike:SetAttribute('FrontRoadDegrees',math.deg(steerAngle))''')
base=base.replace('''   motor.C0=base*CFrame.new(0,math.clamp(w:GetAttribute('Compression') or 0,-0.18,0.18),0)
    *CFrame.Angles(0,i==1 and -steerAngle or 0,0)*CFrame.Angles(spin,0,0)''','''   if i==1 then motor.C0=base*CFrame.Angles(spin,0,0)
   else motor.C0=base*CFrame.new(0,math.clamp(w:GetAttribute('Compression') or 0,-0.18,0.18),0)*CFrame.Angles(spin,0,0) end''')
assert 'i==1 and -steerAngle' not in base
(out/'Controller.server.luau').write_text(base,encoding='utf-8')
pose=pathlib.Path('outputs/YZ250_RIDER_POSE_15/RiderPose.server.luau').read_text(encoding='utf-8').replace('ik.SmoothTime=0.08','ik.SmoothTime=isLeg and 0.08 or 0.035')
(out/'RiderPose.server.luau').write_text(pose,encoding='utf-8')
code='''-- Apply after drive 14 and pose 15, in Edit mode. Preserves a complete model backup.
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
bike.DriveController.Source=[====[CONTROLLER_SOURCE]====]
bike.RiderPose.Source=[====[POSE_SOURCE]====]
bike:SetAttribute('YZ250_SteeringVersion',16);bike:SetAttribute('SteeringRakeDegrees',27.7)
for _,p in parts do p.Anchored=false end
return game.HttpService:JSONEncode({installed=true,pivot={pivot.X,pivot.Y,pivot.Z},rake=27.7,upper_parts=moved.upper,lower_parts=moved.lower})
'''.replace('CONTROLLER_SOURCE',base).replace('POSE_SOURCE',pose)
(out/'INSTALL_STEERING_16.luau').write_text(code,encoding='utf-8')
print('Steering installer assembled')
