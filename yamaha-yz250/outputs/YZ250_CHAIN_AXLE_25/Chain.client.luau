-- Cosmetic chain is evaluated locally for every observer, without physics constraints.
local Run=game:GetService('RunService')
local contexts={}
local radius=.54
local smallRadius=radius*14/44
local function part(parent,name,size,color,shape)
 local p=Instance.new('Part');p.Name=name;p.Size=size;p.Color=color;p.Material=Enum.Material.Metal
 p.Anchored=true;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false;p.CastShadow=false
 if shape then p.Shape=shape end;p.Parent=parent;return p
end
local function path(b)
 local n=b.Chassis.CFrame.RightVector
 local rear=b.C10_REAR_44T_SPROCKET.Position
 local front=b.Chassis.CFrame:PointToWorldSpace(Vector3.new(-.395,-.65,.55))
 local d=(rear-front).Unit;local up=d:Cross(n).Unit
 local theta=math.acos(math.clamp((smallRadius-radius)/(rear-front).Magnitude,-.9,.9))
 local points={}
 local function point(center,r,t) return center+(d*math.cos(t)+up*math.sin(t))*r end
 local ftop=point(front,smallRadius,theta);local rtop=point(rear,radius,theta)
 local fbottom=point(front,smallRadius,-theta);local rbottom=point(rear,radius,-theta)
 for i=0,16 do table.insert(points,ftop:Lerp(rtop,i/16)) end
 for i=1,24 do table.insert(points,point(rear,radius,theta-2*theta*i/24)) end
 for i=1,16 do table.insert(points,rbottom:Lerp(fbottom,i/16)) end
 for i=1,16 do table.insert(points,point(front,smallRadius,-theta-(2*math.pi-2*theta)*i/16)) end
 local lengths={0};local total=0
 for i=2,#points do total+=(points[i]-points[i-1]).Magnitude;lengths[i]=total end
 return points,lengths,total,n,front,up
end
local function sample(points,lengths,total,s)
 s=s%total
 for i=2,#points do
  if s<=lengths[i] then
   local t=(s-lengths[i-1])/math.max(lengths[i]-lengths[i-1],.00001)
   return points[i-1]:Lerp(points[i],t),(points[i]-points[i-1]).Unit
  end
 end
 return points[1],(points[2]-points[1]).Unit
end
local function create(b)
 local points,lengths,total=path(b)
 local count=math.clamp(2*math.floor(total/(2*math.pi*radius/44)/2),60,128)
 local f=Instance.new('Folder');f.Name='YZ250_MovingChain';f.Parent=workspace.CurrentCamera
 local c={folder=f,links={},travel=b:GetAttribute('ChainTravel') or 0,pitch=total/count}
 for i=1,count do
  local color=i%2==0 and Color3.fromRGB(125,111,66) or Color3.fromRGB(72,75,77)
  c.links[i]={part(f,'PlateA',Vector3.new(.014,.046,c.pitch*.9),color),part(f,'PlateB',Vector3.new(.014,.046,c.pitch*.9),color),part(f,'Roller',Vector3.new(.087,.038,.038),Color3.fromRGB(100,103,108),Enum.PartType.Cylinder)}
 end
 c.frontGear=part(f,'DriveSprocket14T',Vector3.new(.035,smallRadius*2,smallRadius*2),Color3.fromRGB(95,98,103),Enum.PartType.Cylinder)
 c.teeth={}
 for i=1,14 do c.teeth[i]=part(f,'Tooth',Vector3.new(.04,.04,.04),Color3.fromRGB(95,98,103)) end
 return c
end
Run.RenderStepped:Connect(function(dt)
 for _,b in workspace:GetChildren() do
  if b:IsA('Model') and b:GetAttribute('YZ250_ChainAxleVersion')==25 and not contexts[b] then contexts[b]=create(b) end
 end
 for b,c in contexts do
  if not b.Parent then c.folder:Destroy();contexts[b]=nil;continue end
  local points,lengths,total,n,front,up=path(b)
  c.travel-=(b:GetAttribute('RearWheelOmega') or 0)*radius*dt
  local synced=b:GetAttribute('ChainTravel') or c.travel
  c.travel+=(synced-c.travel)*(1-math.exp(-8*dt))
  local step=total/#c.links
  for i,link in c.links do
   local p,tangent=sample(points,lengths,total,(i-1)*step+c.travel)
   local cf=CFrame.fromMatrix(p,n,tangent:Cross(n),-tangent)
   link[1].CFrame=cf*CFrame.new(-.039,0,0);link[2].CFrame=cf*CFrame.new(.039,0,0);link[3].CFrame=cf
  end
  local d=up:Cross(n)
  c.frontGear.CFrame=CFrame.fromMatrix(front,n,up,n:Cross(up))
  local phase=c.travel/smallRadius
  for i,tooth in c.teeth do
   local a=phase+i*2*math.pi/14
   tooth.CFrame=CFrame.new(front+(up*math.cos(a)+d*math.sin(a))*smallRadius)
  end
  b:SetAttribute('ChainVisualTravel',c.travel);b:SetAttribute('ChainLinkCount',#c.links)
 end
end)
