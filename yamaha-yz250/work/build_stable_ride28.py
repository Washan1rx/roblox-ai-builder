from pathlib import Path

out=Path('outputs/YZ250_STABLE_RIDE_28')
out.mkdir(exist_ok=True)
source=Path('outputs/YZ250_CHAIN_AXLE_25/Controller.server.luau').read_text(encoding='utf-8')
old="w.WheelMotor.C0=w:GetAttribute('BaseC0')*CFrame.Angles(wheelSpin[i],0,0)"
assert source.count(old)==1
source=source.replace(old,"-- Spin is rendered locally; rotating C0 here makes the physics assembly/network pose jitter.\n  w.WheelMotor.C0=w:GetAttribute('BaseC0')")
source=source.replace('local damping=2*math.sqrt(k*mass/2)*suspension.DampingRatio','local dampingRatio=wheeliePitch<math.rad(3) and .98 or suspension.DampingRatio\n   local damping=2*math.sqrt(k*mass/2)*dampingRatio')
source=source.replace('math.clamp(acceleration/10,-5,3)','math.clamp(acceleration/25,-2,1.2)')
(out/'Controller.server.luau').write_text(source,encoding='utf-8')
camera=(out/'StableCamera.client.luau').read_text(encoding='utf-8')
wheel=(out/'SmoothWheels.client.luau').read_text(encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_ChainDirectionVersion')==27,'Version 27 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local backups=game.ServerStorage.YZ250_Backups
if not backups:FindFirstChild('YZ250_BEFORE_STABLE_RIDE_28') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_STABLE_RIDE_28';clone.Parent=backups
end
"""
install+='b.DriveController.Source=[====['+source+']====]\n'
for name,content in [('YZ250_StableCamera',camera),('YZ250_SmoothWheels',wheel)]:
 install+=f"local s=sp:FindFirstChild('{name}') or Instance.new('LocalScript');s.Name='{name}';s.Source=[====[{content}]====];s.Parent=sp\n"
install+="b:SetAttribute('YZ250_StableRideVersion',28);return 'Stable ride 28 installed'"
(out/'INSTALL_STABLE_RIDE_28.luau').write_text(install,encoding='utf-8')
