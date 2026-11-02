local b=workspace.YZ250_DRIVE_14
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
local original=b.Swingarm:FindFirstChildOfClass("SurfaceAppearance")
local templates=b:FindFirstChild("OriginalChainFrames")
if templates then templates:Destroy() end
templates=Instance.new("Folder");templates.Name="OriginalChainFrames";templates.Parent=b
local map=original:Clone();map.Name="Phase1";map.ColorMap="rbxassetid://119742230832265";map.Parent=templates
local map=original:Clone();map.Name="Phase2";map.ColorMap="rbxassetid://129518082137909";map.Parent=templates
local map=original:Clone();map.Name="Phase3";map.ColorMap="rbxassetid://124232353247903";map.Parent=templates
local map=original:Clone();map.Name="Phase4";map.ColorMap="rbxassetid://72871204376405";map.Parent=templates
sp.YZ250_Chain.Source=[====[-- The original Swingarm mesh/UVs are retained. Only its existing chain strip animates.
local Run=game:GetService('RunService')
local ContentProvider=game:GetService('ContentProvider')
local frames={'rbxassetid://119742230832265','rbxassetid://129518082137909','rbxassetid://124232353247903','rbxassetid://72871204376405'}
local contexts={}
task.spawn(function() pcall(function()ContentProvider:PreloadAsync(frames)end) end)
Run.Heartbeat:Connect(function()
 for _,b in workspace:GetChildren() do
  if b:IsA('Model') and b:GetAttribute('YZ250_OriginalChainVersion')==26 then
   local p=b:FindFirstChild('Swingarm')
   local appearance=p and p:FindFirstChildOfClass('SurfaceAppearance')
   local templates=b:FindFirstChild('OriginalChainFrames')
   if appearance and templates and #templates:GetChildren()==4 and not contexts[b] then
    local maps={}
    for i=1,4 do maps[i]=templates:FindFirstChild('Phase'..i):Clone() end
    contexts[b]={part=p,original=appearance,maps=maps,last=0}
   end
  end
 end
 for b,c in contexts do
  if not b.Parent or not c.part.Parent then
   for _,map in c.maps do map:Destroy() end;contexts[b]=nil;continue
  end
  local travel=b:GetAttribute('ChainTravel') or 0
  local phase=math.floor((travel/.077*4)%4)+1
  if phase~=c.last then
   if c.last==0 then c.original.Parent=nil else c.maps[c.last].Parent=nil end
   c.maps[phase].Parent=c.part;c.last=phase
  end
  b:SetAttribute('OriginalChainPhase',phase)
 end
end)
script.Destroying:Connect(function()
 for _,c in contexts do
  for _,map in c.maps do map:Destroy() end
  if c.part.Parent then c.original.Parent=c.part end
 end
end)
]====]
b:SetAttribute('YZ250_OriginalChainVersion',26);b:SetAttribute('FixedSprocketParts',fixed);return {fixed=fixed,mesh_retained=b.Swingarm.MeshId}