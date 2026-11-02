from pathlib import Path
old=Path('outputs/YZ250_SHIFT_REFERENCE_21');out=Path('outputs/YZ250_REFINEMENT_22');out.mkdir(exist_ok=True)
cfg=(old/'SuspensionConfig.luau').read_text(encoding='utf-8').replace('ReleasePitchAcceleration=1400, ReleasePitchDeceleration=600, ReleasePitchRate=200','ReleasePitchAcceleration=180, ReleasePitchDeceleration=90, ReleasePitchRate=70')
cfg=cfg.replace(' FrontSagRate=', ' FrontVisualExtension=.10, FrontVisualCompression=.65,\n FrontSagRate=')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
dyn=(old/'WheelieDynamics.luau').read_text(encoding='utf-8')
start=dyn.index('function D.land(')
dyn=dyn[:start]+'''function D.land(angle,rate,dt,cfg,brake)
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
'''
(out/'WheelieDynamics.luau').write_text(dyn,encoding='utf-8')
server=(old/'Controller.server.luau').read_text(encoding='utf-8').replace('dt,suspension)\n end\n local transfer','dt,suspension,brakeAmount)\n end\n local transfer')
server=server.replace("  motion[i]+=(compression-motion[i])", "  if i==1 then compression=math.clamp(compression,-suspension.FrontVisualExtension,suspension.FrontVisualCompression) end\n  motion[i]+=(compression-motion[i])")
server=server.replace(" bike:SetAttribute('FrontCompression'", " bike:SetAttribute('FrontAxleJointError',(wheels[1].Position-(fork.CFrame*wheels[1].WheelMotor.C0*wheels[1].WheelMotor.C1:Inverse()).Position).Magnitude)\n bike:SetAttribute('FrontCompression'")
(out/'Controller.server.luau').write_text(server,encoding='utf-8')
pose=(old/'RiderPose.client.luau').read_text(encoding='utf-8').replace('local applied={}','local applied={}\nlocal throttlePose=setmetatable({}, {__mode="k"})')
pose=pose.replace('Run.PreSimulation:Connect(function()', 'Run.PreSimulation:Connect(function(dt)')
pose=pose.replace("   bend('UpperTorso','Waist',-45+14*lift)\n   bend('Head','Neck',25-10*lift)", """   local gas=math.clamp(bike:GetAttribute('ThrottleInput') or 0,0,1)
   local twist=(throttlePose[c] or 0)+(gas-(throttlePose[c] or 0))*(1-math.exp(-12*dt))
   throttlePose[c]=twist
   local braking=math.clamp(bike:GetAttribute('BrakeInput') or 0,0,1)
   bend('UpperTorso','Waist',-32+10*lift-4*twist+3*braking)
   bend('Head','Neck',19-8*lift)
   bend('RightHand','RightWrist',-22*twist)
   if player==Players.LocalPlayer then bike:SetAttribute('ThrottleWristDegrees',-22*twist) end""")
(out/'RiderPose.client.luau').write_text(pose,encoding='utf-8')
# Server pose is exported from the current Studio version before building.
p=(out/'RiderPose.server.original.luau').read_text(encoding='utf-8')
p=p.replace('CFrame.new(0,-0.85,-0.05)', 'CFrame.new(0,-0.75,-0.12)')
p=p.replace('part.Position-forward*0.9+up*0.25+right*(sideSign*1.4)','part.Position+forward*0.15+up*0.60+right*(sideSign*1.0)')
(out/'RiderPose.server.luau').write_text(p,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_ShiftReferenceVersion')==21,'Version 21 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_REFINEMENT_22') then
 local c=b:Clone();c.Name='YZ250_BEFORE_REFINEMENT_22';c.Parent=f
 local p=sp.YZ250_RiderPose:Clone();p.Name='YZ250_POSE_BEFORE_REFINEMENT_22';p.Parent=f
end
"""
for target,file in [('b.SuspensionConfig','SuspensionConfig.luau'),('b.WheelieDynamics','WheelieDynamics.luau'),('b.DriveController','Controller.server.luau'),('b.RiderPose','RiderPose.server.luau'),('sp.YZ250_RiderPose','RiderPose.client.luau')]:
 install+=target+'.Source=[====['+(out/file).read_text(encoding='utf-8')+']====]\n'
install+="b:SetAttribute('YZ250_RefinementVersion',22);return 'Refinement 22 installed'"
(out/'INSTALL_REFINEMENT_22.luau').write_text(install,encoding='utf-8')
