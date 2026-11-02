from pathlib import Path
out=Path('outputs/YZ250_REAR_RESPONSE_24');out.mkdir(exist_ok=True)
cfg=Path('outputs/YZ250_WHEEL_DYNAMICS_23/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace('RearDriveSquat=.18, RearDriveLoadResponse=6','RearDriveSquat=.78, RearDriveLoadResponse=10')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_WheelDynamicsVersion')==23,'Version 23 required')
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_REAR_RESPONSE_24') then
 local c=b:Clone();c.Name='YZ250_BEFORE_REAR_RESPONSE_24';c.Parent=f
end
"""
install+='b.SuspensionConfig.Source=[====['+cfg+']====]\n'
install+="b:SetAttribute('YZ250_RearResponseVersion',24);return 'Rear response 24 installed'"
(out/'INSTALL_REAR_RESPONSE_24.luau').write_text(install,encoding='utf-8')
