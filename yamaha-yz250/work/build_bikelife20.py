import pathlib
out=pathlib.Path('outputs/YZ250_BIKELIFE_20')
old=pathlib.Path('outputs/YZ250_RESPONSE_19')
cfg=(old/'SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace(' MaxWheelieDegrees=180,', ''' BalanceEntry=52, BalanceFullStart=65, BalanceFullEnd=87, BalanceExit=102,
 BalanceDriveReduction=.68, BalanceDamping=7, BalanceRiseRate=20, BalanceDropRate=70,
 WheelieLeanDegrees=24, WheelieLeanResponse=8, WheelieLeanReturn=6,
 WheelieYawCoupling=.45,
 MaxWheelieDegrees=180,''')
cfg=cfg.replace('WheelieMaxYawRate=0.65','WheelieMaxYawRate=0.85')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
base=(old/'Controller.server.luau').read_text(encoding='utf-8')
base=base.replace('local gain=math.clamp((100-math.deg(wheeliePitch))/70,0,1)', '''local degree=math.deg(wheeliePitch)
  local fade=math.clamp((degree-100)/35,0,1)
  local gain=1-fade*fade*(3-2*fade)''')
base=base.replace('local desiredLean=-steer*math.rad(12)*math.clamp(math.abs(speed)/20,0,1)*gain', 'local desiredLean=-steer*math.rad(suspension.WheelieLeanDegrees)*math.clamp(math.abs(speed)/20,0,1)*gain')
base=base.replace('wheelieLean+=(desiredLean-wheelieLean)*(1-math.exp(-5*dt))', '''local leanResponse=math.abs(desiredLean)>math.abs(wheelieLean) and suspension.WheelieLeanResponse or suspension.WheelieLeanReturn
  wheelieLean+=(desiredLean-wheelieLean)*(1-math.exp(-leanResponse*dt))''')
base=base.replace('local balanceYaw=-gravity*math.tan(wheelieLean)/math.max(math.abs(speed),12)', 'local balanceYaw=-gravity*math.tan(wheelieLean)/math.max(math.abs(speed),12)*suspension.WheelieYawCoupling')
base=base.replace('balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(pitch,0,roll)', '''-- Bank about the travel direction before raising the front: side lean remains visible at high pitch.
 balance.CFrame=CFrame.lookAt(Vector3.zero,dir,up)*CFrame.Angles(0,0,roll)*CFrame.Angles(pitch,0,0)''')
base=base.replace(" bike:SetAttribute('WheeliePitchRate'", " bike:SetAttribute('BalanceAssistWeight',dynamics.balanceWeight(wheeliePitch,suspension))\n bike:SetAttribute('WheelieLeanDegrees',math.deg(roll))\n bike:SetAttribute('WheeliePitchRate'")
(out/'Controller.server.luau').write_text(base,encoding='utf-8')
dyn=(out/'WheelieDynamics.luau').read_text(encoding='utf-8')
install='''-- Apply in Edit mode to response 19; does not publish the experience.
local b=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(b and b:GetAttribute('YZ250_ResponseVersion')==19,'Response 19 required')
local folder=game.ServerStorage:FindFirstChild('YZ250_Backups')
assert(folder,'Backup folder missing')
if not folder:FindFirstChild('YZ250_BEFORE_BIKELIFE_20') then local c=b:Clone();c.Name='YZ250_BEFORE_BIKELIFE_20';c.Parent=folder end
b.SuspensionConfig.Source=[====[CONFIG]====]
b.WheelieDynamics.Source=[====[DYNAMICS]====]
b.DriveController.Source=[====[SERVER]====]
b:SetAttribute('YZ250_BikelifeVersion',20)
b:SetAttribute('ReferenceVideoId','hbFqgPPoqls')
return 'Video-inspired balance and swerves 20 installed; press Play to test'
'''
for marker,s in [('CONFIG',cfg),('DYNAMICS',dyn),('SERVER',base)]:
 assert ']====]' not in s
 install=install.replace(marker,s)
(out/'INSTALL_BIKELIFE_20.luau').write_text(install,encoding='utf-8')
print('Video-reference setup 20 prepared')
