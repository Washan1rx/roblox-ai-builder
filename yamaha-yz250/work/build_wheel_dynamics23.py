from pathlib import Path
old=Path('outputs/YZ250_REFINEMENT_22');out=Path('outputs/YZ250_WHEEL_DYNAMICS_23');out.mkdir(exist_ok=True)
cfg=(old/'SuspensionConfig.luau').read_text(encoding='utf-8').replace('FrontVisualExtension=.10','FrontVisualExtension=.02')
cfg=cfg.replace(' FrontSagRate=', ''' FrontMotionResponse=4.5, FrontMotionSpeed=.20,
 FrontBearingDrag=.12, FrontBearingFriction=.25, FrontContactResponse=18,
 RearContactResponse=15, RearAirDrive=140, RearAirDrag=1.8, RearBrakeDrag=35,
 RearDriveSquat=.18, RearDriveLoadResponse=6,
 FrontSagRate=''')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
server=(old/'Controller.server.luau').read_text(encoding='utf-8')
server=server.replace('local spin=0', 'local wheelSpin={0,0}\nlocal wheelOmega={0,0}\nlocal rearDriveLoad=0')
server=server.replace(' local contacts=0', ''' local desiredLoad=math.max(throttle,0)*(1-brakeInput)*math.clamp(wheeliePitch/math.rad(30),0,1)
 rearDriveLoad+=(desiredLoad-rearDriveLoad)*(1-math.exp(-suspension.RearDriveLoadResponse*dt))
 local contacts=0''')
server=server.replace('   local lift=math.clamp(dryMass*gravity/2+k*compression+bumpForce-damping*pointVelocity,0,mass*gravity*5)', '''   -- Rear drive load changes the actual spring equilibrium, not just the mesh position.
   local driveLoad=i==2 and k*suspension.RearDriveSquat*rearDriveLoad or 0
   local lift=math.clamp(dryMass*gravity/2+k*compression+bumpForce-damping*pointVelocity-driveLoad,0,mass*gravity*5)''')
server=server.replace('  motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))', '''  if i==1 then
   if not grounded[1] then compression=0 end
   local change=(compression-motion[i])*(1-math.exp(-suspension.FrontMotionResponse*dt))
   motion[i]+=math.clamp(change,-suspension.FrontMotionSpeed*dt,suspension.FrontMotionSpeed*dt)
  else motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt)) end''')
start=server.index(' animationClock+=dt')
end=server.index("  bike:SetAttribute('ForwardSpeed'",start)
server=server[:start]+''' -- Front is free-running in the air; only the rear is coupled to the engine/brake.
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
  w.WheelMotor.C0=w:GetAttribute('BaseC0')*CFrame.Angles(wheelSpin[i],0,0)
 end
 bike:SetAttribute('FrontWheelOmega',wheelOmega[1]);bike:SetAttribute('RearWheelOmega',wheelOmega[2])
 bike:SetAttribute('RearDriveLoad',rearDriveLoad)
 animationClock+=dt
 if animationClock>1/25 then
  animationClock=0
'''+server[end:]
server=server.replace('  resetPending=false\n  body.CFrame', '  resetPending=false\n  wheelSpin={0,0};wheelOmega={0,0};rearDriveLoad=0\n  body.CFrame')
(out/'Controller.server.luau').write_text(server,encoding='utf-8')
pose=(old/'RiderPose.client.luau').read_text(encoding='utf-8').replace('-32+10*lift-4*twist+3*braking','-32+10*lift+3*braking')
# Wrist animation is the only pose contribution driven by throttle.
(out/'RiderPose.client.luau').write_text(pose,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_RefinementVersion')==22,'Version 22 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_WHEEL_DYNAMICS_23') then
 local c=b:Clone();c.Name='YZ250_BEFORE_WHEEL_DYNAMICS_23';c.Parent=f
 local p=sp.YZ250_RiderPose:Clone();p.Name='YZ250_POSE_BEFORE_WHEEL_DYNAMICS_23';p.Parent=f
end
"""
for target,name in [('b.SuspensionConfig','SuspensionConfig.luau'),('b.DriveController','Controller.server.luau'),('sp.YZ250_RiderPose','RiderPose.client.luau')]:
 install+=target+'.Source=[====['+(out/name).read_text(encoding='utf-8')+']====]\n'
install+="b:SetAttribute('YZ250_WheelDynamicsVersion',23);return 'Wheel dynamics 23 installed'"
(out/'INSTALL_WHEEL_DYNAMICS_23.luau').write_text(install,encoding='utf-8')
