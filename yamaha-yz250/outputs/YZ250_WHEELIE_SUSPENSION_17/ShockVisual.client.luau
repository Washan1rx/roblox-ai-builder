-- Morph only the original rear coil and piston. Physics works independently of EditableMesh.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local AssetService=game:GetService('AssetService')
local bike=workspace:WaitForChild('YZ250_DRIVE_14')
local frame=bike:WaitForChild('Frame')
local lower=bike.Physics:WaitForChild('RearArm')
local editor,backup
local ok,err=pcall(function()
 editor=AssetService:CreateEditableMeshAsync(Content.fromUri(frame.MeshId))
 assert(editor,'Editable mesh memory budget exhausted')
 local parents,points,keys={},{},{}
 local function root(k)
  while parents[k]~=k do parents[k]=parents[parents[k]];k=parents[k] end
  return k
 end
 for _,id in editor:GetVertices() do
  local v=editor:GetPosition(id)
  local k=string.format('%.4f,%.4f,%.4f',v.X,v.Y,v.Z)
  keys[id]=k;points[k]=v;parents[k]=k
 end
 for _,face in editor:GetFaces() do
  local ids=editor:GetFaceVertices(face);local a=root(keys[ids[1]])
  for i=2,#ids do parents[root(keys[ids[i]])]=a end
 end
 local groups={}
 for k,v in points do
  local r=root(k);local g=groups[r]
  if not g then g={count=0,lo=v,hi=v};groups[r]=g end
  g.count+=1;g.lo=g.lo:Min(v);g.hi=g.hi:Max(v)
 end
 local coil,shaft
 for r,g in groups do
  local mid=(g.lo+g.hi)/2
  if g.count==357 and (mid-Vector3.new(-3.75057,-11.15477,.08565)).Magnitude<.1 then coil=r end
  if g.count==16 and (mid-Vector3.new(-3.25063,-10.67867,.08392)).Magnitude<.1 then shaft=r end
 end
 assert(coil,'Original coil component could not be identified')
 local scale=frame.Size/frame.MeshSize
 local topRaw=frame:GetAttribute('ShockTopRaw')
 local bottomRaw=frame:GetAttribute('ShockBottomRaw')
 local axis=bottomRaw-topRaw
 local selected={}
 for id,k in keys do
  local r=root(k)
  if r==coil or r==shaft then
   local v=editor:GetPosition(id)
   selected[id]={rest=v,weight=r==shaft and 1 or math.clamp((v-topRaw):Dot(axis)/axis:Dot(axis),0,1)}
  end
 end
 local temp=AssetService:CreateMeshPartAsync(Content.fromObject(editor))
 backup=frame:Clone()
 local size,cf,texture=frame.Size,frame.CFrame,frame.TextureID
 frame:ApplyMesh(temp);frame.Size=size;frame.CFrame=cf;frame.TextureID=texture;temp:Destroy()
 bike:SetAttribute('ShockMeshStatus','Active')
 local elapsed=0
 Run.Heartbeat:Connect(function(dt)
  elapsed+=dt;if elapsed<1/25 then return end;elapsed=0
  if not frame.Parent or not lower.Parent then return end
  local bottomWorld=lower:FindFirstChild('ShockBottom').WorldPosition
  local newBottom=frame.CFrame:PointToObjectSpace(bottomWorld)/scale
  local delta=newBottom-bottomRaw
  for id,p in selected do editor:SetPosition(id,p.rest+delta*p.weight) end
  bike:SetAttribute('ShockCoilLength',((bottomRaw-topRaw+delta)*scale).Magnitude)
 end)
end)
if not ok then
 bike:SetAttribute('ShockMeshStatus','Unavailable: '..tostring(err))
 if editor then editor:Destroy() end
 warn('YZ250: rear shock visual unavailable; suspension physics remains active: '..tostring(err))
end
script.Destroying:Connect(function()
 if backup then if frame.Parent then frame:ApplyMesh(backup) end;backup:Destroy() end
 if editor then editor:Destroy() end
end)
