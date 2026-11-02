from pathlib import Path
import json
out=Path('outputs/YZ250_ORIGINAL_CHAIN_26')
ids=json.loads((out/'TEXTURE_IDS.json').read_text())['frames']
source=(out/'OriginalChain.client.luau').read_text(encoding='utf-8')
source=source.replace('ASSET_IDS','{'+','.join(repr(x) for x in ids)+'}')
(out/'OriginalChain.client.luau').write_text(source,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_ChainAxleVersion')==25,'Version 25 required')
local f=game.ServerStorage.YZ250_Backups
local sp=game.StarterPlayer.StarterPlayerScripts
if not f:FindFirstChild('YZ250_BEFORE_ORIGINAL_CHAIN_26') then
 local c=b:Clone();c.Name='YZ250_BEFORE_ORIGINAL_CHAIN_26';c.Parent=f
 local p=sp.YZ250_Chain:Clone();p.Name='YZ250_CHAIN_BEFORE_ORIGINAL_CHAIN_26';p.Parent=f
end
local fixed=0
for _,p in b:GetDescendants() do
 if p:IsA('BasePart') and (p.Name=='C10_REAR_44T_SPROCKET' or p.Name:match('^C10_SPROCKET_')) then
  for _,w in b:GetDescendants() do
   if w:IsA('WeldConstraint') and (w.Part1==p or w.Part0==p) then w:Destroy() end
  end
  local w=Instance.new('WeldConstraint');w.Name='FixedSprocket26';w.Part0=b.Physics.RearArm;w.Part1=p;w.Parent=b.Physics
  fixed+=1
 end
end
"""
install+='local original=b.Swingarm:FindFirstChildOfClass("SurfaceAppearance")\n'
install+='local templates=b:FindFirstChild("OriginalChainFrames")\nif templates then templates:Destroy() end\ntemplates=Instance.new("Folder");templates.Name="OriginalChainFrames";templates.Parent=b\n'
for i,asset in enumerate(ids,1):
 install+=f'local map=original:Clone();map.Name="Phase{i}";map.ColorMap="{asset}";map.Parent=templates\n'
install+='sp.YZ250_Chain.Source=[====['+source+']====]\n'
install+="b:SetAttribute('YZ250_OriginalChainVersion',26);b:SetAttribute('FixedSprocketParts',fixed);return {fixed=fixed,mesh_retained=b.Swingarm.MeshId}"
(out/'INSTALL_ORIGINAL_CHAIN_26.luau').write_text(install,encoding='utf-8')
