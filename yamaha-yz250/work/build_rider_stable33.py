from pathlib import Path
out=Path('outputs/YZ250_RIDER_STABLE_33');out.mkdir(exist_ok=True)
client=(out/'RiderPose.client.luau').read_text(encoding='utf-8')
server=Path('outputs/YZ250_REFINEMENT_22/RiderPose.server.luau').read_text(encoding='utf-8')
server=server.replace('ik.SmoothTime=isLeg and 0.08 or 0.035','ik.SmoothTime=isLeg and 0.08 or 0.05')
server=server.rstrip()+'\n'
(out/'RiderPose.server.luau').write_text(server,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_EntrySpeedVersion')==32,'Version 32 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_RIDER_STABLE_33') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_RIDER_STABLE_33';clone.Parent=f
 local rider=sp.YZ250_RiderPose:Clone();rider.Name='YZ250_RIDER_BEFORE_STABLE_33';rider.Parent=f
end
"""
install+='b.RiderPose.Source=[====['+server+']====]\n'
install+='sp.YZ250_RiderPose.Source=[====['+client+']====]\n'
install+="b:SetAttribute('YZ250_RiderStableVersion',33);return 'Stable rider 33 installed; restart Play'"
(out/'INSTALL_RIDER_STABLE_33.luau').write_text(install,encoding='utf-8')
