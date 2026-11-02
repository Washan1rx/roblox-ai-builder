-- The original Swingarm mesh/UVs are retained. Only its existing chain strip animates.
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
  local step=-travel/.077*4
  if step~=step or math.abs(step)==math.huge then step=0 end
  -- Floor first: floating modulo of a tiny negative value can round up to 4.
  local phase=(math.floor(step)%4)+1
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
