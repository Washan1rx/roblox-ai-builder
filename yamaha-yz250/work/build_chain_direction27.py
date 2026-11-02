from pathlib import Path
out=Path('outputs/YZ250_CHAIN_DIRECTION_27');out.mkdir(exist_ok=True)
source=Path('outputs/YZ250_ORIGINAL_CHAIN_26/OriginalChain.client.luau').read_text(encoding='utf-8')
source=source.replace('local phase=math.floor((travel/.077*4)%4)+1','local phase=math.floor((-travel/.077*4)%4)+1')
(out/'OriginalChain.client.luau').write_text(source,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_OriginalChainVersion')==26,'Version 26 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_CHAIN_DIRECTION_27') then
 local c=b:Clone();c.Name='YZ250_BEFORE_CHAIN_DIRECTION_27';c.Parent=f
 local p=sp.YZ250_Chain:Clone();p.Name='YZ250_CHAIN_BEFORE_DIRECTION_27';p.Parent=f
end
local count=0
for _,p in b:GetDescendants() do
 if p:IsA('BasePart') and (p.Name=='C10_REAR_44T_SPROCKET' or p.Name:match('^C10_SPROCKET_')) then
  for _,w in b:GetDescendants() do
   if w:IsA('WeldConstraint') and (w.Part1==p or w.Part0==p) then w:Destroy() end
  end
  local w=Instance.new('WeldConstraint');w.Name='SprocketWheel27';w.Part0=b.Physics.Rear;w.Part1=p;w.Parent=b.Physics
  count+=1
 end
end
"""
install+='sp.YZ250_Chain.Source=[====['+source+']====]\n'
install+="b:SetAttribute('YZ250_ChainDirectionVersion',27);return {existing_sprocket_parts=count}"
(out/'INSTALL_CHAIN_DIRECTION_27.luau').write_text(install,encoding='utf-8')
