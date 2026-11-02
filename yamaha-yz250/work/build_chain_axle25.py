from pathlib import Path
out=Path('outputs/YZ250_CHAIN_AXLE_25');out.mkdir(exist_ok=True)
cfg=Path('outputs/YZ250_REAR_RESPONSE_24/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace(' FrontSagRate=', ' RearWheelieSag=.20, RearBumpStart=.28, RearTravel=.50, RearVisualSpeed=.65,\n FrontSagRate=')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
s=Path('outputs/YZ250_WHEEL_DYNAMICS_23/Controller.server.luau').read_text(encoding='utf-8')
s=s.replace('local rearDriveLoad=0','local rearDriveLoad=0\nlocal chainTravel=0',1)
s=s.replace('   local bump=math.max(compression-suspension.BumpStart,0)\n   local bumpForce=k*5*bump*bump/(suspension.Travel-suspension.BumpStart)', '''   local rearBlend=i==2 and math.clamp((math.deg(wheeliePitch)-3)/15,0,1) or 0
   local bumpStart=i==2 and suspension.RearBumpStart or suspension.BumpStart
   local maxTravel=i==2 and suspension.RearTravel or suspension.Travel
   local bump=math.max(compression-bumpStart,0)
   local bumpForce=k*5*bump*bump/(maxTravel-bumpStart)
   -- Transfer support to the rear as the front lifts, instead of collapsing the spring.
   local preload=dryMass*gravity/2+rearBlend*(mass*gravity-dryMass*gravity/2-k*suspension.RearWheelieSag)''')
s=s.replace('dryMass*gravity/2+k*compression+bumpForce-damping*pointVelocity-driveLoad','preload+k*compression+bumpForce-damping*pointVelocity-driveLoad')
s=s.replace('  else motion[i]+=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt)) end', '''  else
   compression=math.min(compression,suspension.RearTravel)
   local change=(compression-motion[i])*(1-math.exp(-suspension.MotionResponse*dt))
   motion[i]+=math.clamp(change,-suspension.RearVisualSpeed*dt,suspension.RearVisualSpeed*dt)
  end''')
s=s.replace(" local swingAngle=-math.asin(math.clamp(motion[2]/rearArm:GetAttribute('ArmLength'),-0.35,0.35))", ''' local axleBase=wheels[2]:GetAttribute('BaseC0').Position
 local armLength=rearArm:GetAttribute('ArmLength')
 local swingAngle=math.asin(math.clamp(axleBase.Y/armLength,-1,1))-math.asin(math.clamp((axleBase.Y+motion[2])/armLength,-1,1))''')
s=s.replace(" bike:SetAttribute('RearDriveLoad',rearDriveLoad)", " chainTravel-=wheelOmega[2]*.54*dt\n bike:SetAttribute('ChainTravel',chainTravel)\n bike:SetAttribute('RearSwingDegrees',math.deg(swingAngle))\n bike:SetAttribute('RearAxleHeight',motion[2])\n bike:SetAttribute('RearDriveLoad',rearDriveLoad)")
s=s.replace('  wheelSpin={0,0};wheelOmega={0,0};rearDriveLoad=0','  wheelSpin={0,0};wheelOmega={0,0};rearDriveLoad=0;chainTravel=0')
(out/'Controller.server.luau').write_text(s,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_RearResponseVersion')==24,'Version 24 required')
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_CHAIN_AXLE_25') then local c=b:Clone();c.Name='YZ250_BEFORE_CHAIN_AXLE_25';c.Parent=f end
local sp=game.StarterPlayer.StarterPlayerScripts
local chain=sp:FindFirstChild('YZ250_Chain')
if not chain then chain=Instance.new('LocalScript');chain.Name='YZ250_Chain';chain.Parent=sp end
"""
for target,file in [('b.SuspensionConfig','SuspensionConfig.luau'),('b.DriveController','Controller.server.luau'),('chain','Chain.client.luau')]:
 install+=target+'.Source=[====['+(out/file).read_text(encoding='utf-8')+']====]\n'
install+="b:SetAttribute('YZ250_ChainAxleVersion',25);return 'Chain and axle 25 installed'"
(out/'INSTALL_CHAIN_AXLE_25.luau').write_text(install,encoding='utf-8')
