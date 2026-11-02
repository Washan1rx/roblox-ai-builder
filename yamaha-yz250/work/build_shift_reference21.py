"""Build a reversible Studio patch on top of the delivered version 20."""
from pathlib import Path

out=Path('outputs/YZ250_SHIFT_REFERENCE_21')
old=Path('outputs/YZ250_BIKELIFE_20')
server=(old/'Controller.server.luau').read_text(encoding='utf-8')
server=server.replace('math.clamp((speedLimit-speed)/10,0,1)', 'math.clamp((speedLimit-speed)/suspension.AccelerationFadeRange,0,1)')
server=server.replace('  pitchRate=0\n  wheeliePitch=math.max(0,wheeliePitch-math.rad(55)*dt)', '  wheeliePitch,pitchRate=dynamics.land(wheeliePitch,pitchRate,dt,suspension)')
server=server.replace(" bike:SetAttribute('WheelieMode',wheelieMode)", " bike:SetAttribute('WheelieMode',wheelieMode)\n bike:SetAttribute('ThrottleInput',throttle);bike:SetAttribute('BrakeInput',brakeInput)\n bike:SetAttribute('ActualPitchDegrees',math.deg(math.asin(math.clamp(body.CFrame.LookVector.Y,-1,1))))")
server=server.replace("  bike:SetAttribute('SpeedKmh'", "  bike:SetAttribute('SpeedMph',math.floor(math.abs(speed)*.62634216+.5))\n  bike:SetAttribute('SpeedKmh'")
server=server.replace(' balance.MaxTorque=mass*gravity*wheelbase*(contacts>0 and 8 or 0.6)', ''' local fastAttitude=wheelieMode or wheeliePitch>math.rad(1) or math.abs(body.CFrame.LookVector.Y)>.10
 balance.Responsiveness=fastAttitude and suspension.WheelieBalanceResponse or cfg.BalanceResponse
 balance.MaxTorque=mass*gravity*wheelbase*(contacts>0 and suspension.WheelieTorqueFactor or 0.6)''')
(out/'Controller.server.luau').write_text(server,encoding='utf-8')
config=Path('outputs/YZ250_DRIVE_14/Config.luau').read_text(encoding='utf-8')
config=config.replace('Acceleration=34','Acceleration=28.5').replace('InputTimeout=0.65','InputTimeout=0.35')
(out/'Config.luau').write_text(config,encoding='utf-8')
pose=Path('outputs/YZ250_RIDER_POSE_15/RiderPose.client.luau').read_text(encoding='utf-8')
pose=pose.replace("   bend('UpperTorso','Waist',-45)\n   bend('Head','Neck',25)", "   local lift=math.clamp((bike:GetAttribute('WheelieDegrees') or 0)/75,0,1)\n   bend('UpperTorso','Waist',-45+14*lift)\n   bend('Head','Neck',25-10*lift)")
(out/'RiderPose.client.luau').write_text(pose,encoding='utf-8')
install="""-- Apply in Edit to version 20. Saves backups; does not publish the experience.
local b=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(b and b:GetAttribute('YZ250_BikelifeVersion')==20,'Version 20 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local input=assert(sp:FindFirstChild('YZ250_DriveInput'),'Input missing')
local pose=assert(sp:FindFirstChild('YZ250_RiderPose'),'Pose missing')
local folder=assert(game.ServerStorage:FindFirstChild('YZ250_Backups'),'Backup folder missing')
if not folder:FindFirstChild('YZ250_BEFORE_SHIFT_REFERENCE_21') then
 local c=b:Clone();c.Name='YZ250_BEFORE_SHIFT_REFERENCE_21';c.Parent=folder
 local f=Instance.new('Folder');f.Name='YZ250_CLIENT_BEFORE_SHIFT_REFERENCE_21';f.Parent=folder
 input:Clone().Parent=f;pose:Clone().Parent=f
end
"""
for target,name in [('b.Config','Config.luau'),('b.SuspensionConfig','SuspensionConfig.luau'),('b.WheelieDynamics','WheelieDynamics.luau'),('b.DriveController','Controller.server.luau'),('input','Input.client.luau'),('pose','RiderPose.client.luau')]:
    source=(out/name).read_text(encoding='utf-8')
    assert ']====]' not in source
    install+=f'{target}.Source=[====[{source}]====]\n'
install+="""b:SetAttribute('YZ250_ShiftReferenceVersion',21)
b:SetAttribute('WheelieControl','Hold Shift + throttle; release Shift to land')
b:SetAttribute('LocalReference','Desktop 2026.11.02 - 11.37.38.02.mp4')
return 'Shift-reference 21 installed in Edit; Play-test before saving'
"""
(out/'INSTALL_SHIFT_REFERENCE_21.luau').write_text(install,encoding='utf-8')
print('Version 21 scripts and reversible installer prepared')
