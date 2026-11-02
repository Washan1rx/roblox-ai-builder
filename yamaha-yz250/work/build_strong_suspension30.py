from pathlib import Path
out=Path('outputs/YZ250_STRONG_SUSPENSION_30');out.mkdir(exist_ok=True)
controller=Path('outputs/YZ250_WHEELIE_SMOOTH_29/Controller.server.luau').read_text(encoding='utf-8')
cfg=Path('outputs/YZ250_CHAIN_AXLE_25/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace('RearDriveSquat=.78','RearDriveSquat=1.60')
cfg=cfg.replace('RearBumpStart=.28, RearTravel=.50, RearVisualSpeed=.65','RearBumpStart=.44, RearTravel=.78, RearVisualSpeed=1.10')
cfg=cfg.replace('DampingRatio=0.82, MotionResponse=14','DampingRatio=0.82, MotionResponse=10')
(out/'Controller.server.luau').write_text(controller,encoding='utf-8')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_WheelieSmoothVersion')==29,'Version 29 required')
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_STRONG_SUSPENSION_30') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_STRONG_SUSPENSION_30';clone.Parent=f
end
"""
install+='b.DriveController.Source=[====['+controller+']====]\n'
install+='b.SuspensionConfig.Source=[====['+cfg+']====]\n'
install+="b:SetAttribute('YZ250_StrongSuspensionVersion',30);return 'Strong suspension 30 installed; restart Play'"
(out/'INSTALL_STRONG_SUSPENSION_30.luau').write_text(install,encoding='utf-8')
