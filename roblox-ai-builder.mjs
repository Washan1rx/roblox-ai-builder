
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { createInterface } from 'node:readline/promises';
import { stdin, stdout } from 'node:process';
import { join } from 'node:path';

const rl = createInterface({ input: stdin, output: stdout });

const client = new Client({
  name: 'Los-Santos-V7',
  version: '7.0.0'
});

const LUAU = String.raw`
local W = game:GetService("Workspace")
local L = game:GetService("Lighting")
local T = game:GetService("Terrain")

local oldNames = {
 "AI_NYC_V6","AI_NYC_V5","AI_NYC_CITY_V4",
 "AI_NYC_MEGA_V3","AI_NYC_Detailed",
 "AI_NYC_District","LOS_SANTOS_V7"
}

for _,name in ipairs(oldNames) do
 local old = W:FindFirstChild(name)
 if old then old:Destroy() end
end

local city = Instance.new("Model")
city.Name = "LOS_SANTOS_V7"
city.Parent = W

local rng = Random.new(72519)
local totalBuildings = 0

local C = {
 asphalt=Color3.fromRGB(46,48,51),
 concrete=Color3.fromRGB(175,171,162),
 sidewalk=Color3.fromRGB(190,186,177),
 white=Color3.fromRGB(238,235,221),
 yellow=Color3.fromRGB(230,184,62),
 dark=Color3.fromRGB(32,36,40),
 steel=Color3.fromRGB(93,101,107),
 glass=Color3.fromRGB(75,129,154),
 sand=Color3.fromRGB(224,197,147),
 grass=Color3.fromRGB(82,132,76),
 leaves=Color3.fromRGB(45,111,64),
 bark=Color3.fromRGB(112,82,55),
 red=Color3.fromRGB(180,55,48),
 water=Color3.fromRGB(65,151,184),
 stone=Color3.fromRGB(165,157,144)
}

local wallColors = {
 Color3.fromRGB(226,206,179),
 Color3.fromRGB(196,164,139),
 Color3.fromRGB(152,105,86),
 Color3.fromRGB(110,118,126),
 Color3.fromRGB(218,211,195),
 Color3.fromRGB(181,153,126),
 Color3.fromRGB(135,91,75),
 Color3.fromRGB(203,185,154),
 Color3.fromRGB(145,153,147),
 Color3.fromRGB(238,219,189)
}

local function folder(name,parent)
 local m=Instance.new("Model")
 m.Name=name
 m.Parent=parent or city
 return m
end

local function block(parent,name,x,y,z,sx,sy,sz,color,material)
 assert(typeof(color)=="Color3","Bad color: "..name)
 local p=Instance.new("Part")
 p.Name=name
 p.Size=Vector3.new(sx,sy,sz)
 p.CFrame=CFrame.new(x,y,z)
 p.Color=color
 p.Material=material or Enum.Material.SmoothPlastic
 p.Anchored=true
 p.TopSurface=Enum.SurfaceType.Smooth
 p.BottomSurface=Enum.SurfaceType.Smooth
 p.Parent=parent
 return p
end

local function ball(parent,name,x,y,z,sx,sy,sz,color)
 local p=block(parent,name,x,y,z,sx,sy,sz,color)
 p.Shape=Enum.PartType.Ball
 return p
end

local function slope(parent,name,x,y,z,sx,sy,sz,color,rot)
 local p=Instance.new("WedgePart")
 p.Name=name
 p.Size=Vector3.new(sx,sy,sz)
 p.CFrame=CFrame.new(x,y,z)*CFrame.Angles(0,rot or 0,0)
 p.Color=color
 p.Material=Enum.Material.Concrete
 p.Anchored=true
 p.Parent=parent
 return p
end

local function line(parent,name,a,b,width,color)
 local d=b-a
 if d.Magnitude<.01 then return end
 local p=block(parent,name,0,0,0,width,width,d.Magnitude,color)
 p.CFrame=CFrame.lookAt((a+b)*.5,b)
 return p
end

local function sign(parent,words,x,y,z,w)
 local p=block(parent,"Sign",x,y,z,w,2,.22,C.dark)
 local ui=Instance.new("SurfaceGui")
 ui.Face=Enum.NormalId.Front
 ui.PixelsPerStud=25
 ui.Parent=p
 local label=Instance.new("TextLabel")
 label.Size=UDim2.fromScale(1,1)
 label.BackgroundTransparency=1
 label.Text=words
 label.TextScaled=true
 label.Font=Enum.Font.GothamBold
 label.TextColor3=C.white
 label.Parent=ui
end

-- ================================
-- NATURAL VEGETATION
-- ================================

local function palm(x,z,height)
 local m=folder("CaliforniaPalm")
 height=height or rng:NextNumber(13,22)

 local sections=6
 for i=1,sections do
  local y=(i-.5)*height/sections
  local bend=math.sin(i/sections*1.5)*1.2
  block(m,"PalmTrunk",x+bend,y,z,
   1.2-i*.08,height/sections+.15,
   1.2-i*.08,C.bark,Enum.Material.Wood)
 end

 local topX=x+math.sin(1.5)*1.2

 for i=1,8 do
  local a=i*math.pi/4
  local dx=math.cos(a)
  local dz=math.sin(a)

  local start=Vector3.new(topX,height,z)
  local middle=Vector3.new(
   topX+dx*5,height+2,z+dz*5)
  local finish=Vector3.new(
   topX+dx*10,height-2,z+dz*10)

  line(m,"PalmFrond",start,middle,1.15,C.leaves)
  line(m,"PalmFrond",middle,finish,.85,C.leaves)
 end
end

local function tree(x,z,scale)
 scale=scale or 1
 local m=folder("ParkTree")

 block(m,"Trunk",x,4*scale,z,
  1.1*scale,8*scale,1.1*scale,
  C.bark,Enum.Material.Wood)

 for _,v in ipairs({
  {-3,9,0,6},
  {3,10,1,7},
  {0,12,-2,8},
  {0,13,2,6}
 }) do
  ball(m,"Foliage",
   x+v[1]*scale,v[2]*scale,z+v[3]*scale,
   v[4]*scale,v[4]*scale,v[4]*scale,
   C.leaves)
 end
end

local function bench(x,z)
 local m=folder("Bench")
 block(m,"Seat",x,1.5,z,5,.3,1.6,C.bark)
 block(m,"Back",x,2.5,z+.7,5,1.6,.2,C.bark)

 for _,dx in ipairs({-2,2}) do
  block(m,"Leg",x+dx,.8,z,.2,1.6,.2,C.steel)
 end
end

local function lamp(x,z)
 local m=folder("StreetLight")
 block(m,"Pole",x,8,z,.4,16,.4,C.steel)
 block(m,"Arm",x+2.5,15.5,z,5,.22,.22,C.steel)

 local head=block(m,"Light",x+5,15.3,z,
  2,.45,1.2,C.white)

 local light=Instance.new("PointLight")
 light.Brightness=.35
 light.Range=23
 light.Parent=head
end

-- ================================
-- REAL CITY ROADS
-- ================================

local roads=folder("RoadNetwork")

block(city,"Ground",0,-1,0,
 2400,2,2200,C.grass,Enum.Material.Grass)

local function roadX(z,x1,x2,width)
 local center=(x1+x2)/2
 local len=x2-x1

 block(roads,"EastWestAsphalt",center,.12,z,
  len,.2,width,C.asphalt,Enum.Material.Asphalt)

 for x=x1+20,x2-20,24 do
  block(roads,"LaneDash",x,.25,z,
   9,.03,.25,C.yellow)
 end

 for _,side in ipairs({-1,1}) do
  block(roads,"Sidewalk",center,.32,
   z+side*(width/2+6),
   len,.45,11,C.sidewalk)

  block(roads,"Curb",center,.39,
   z+side*(width/2+.45),
   len,.55,.7,C.concrete)
 end
end

local function roadZ(x,z1,z2,width)
 local center=(z1+z2)/2
 local len=z2-z1

 block(roads,"NorthSouthAsphalt",x,.13,center,
  width,.2,len,C.asphalt,Enum.Material.Asphalt)

 for z=z1+20,z2-20,24 do
  block(roads,"LaneDash",x,.26,z,
   .25,.03,9,C.yellow)
 end

 for _,side in ipairs({-1,1}) do
  block(roads,"Sidewalk",
   x+side*(width/2+6),.32,center,
   11,.45,len,C.sidewalk)

  block(roads,"Curb",
   x+side*(width/2+.45),.39,center,
   .7,.55,len,C.concrete)
 end
end

-- Wide boulevards and long streets.
-- No tiny intersections every 70 studs.
local horizontal={-700,-320,120,540}
local vertical={-750,-250,300,850}

for i,z in ipairs(horizontal) do
 roadX(z,-1050,1050,(i==2 or i==3) and 32 or 23)
end

for i,x in ipairs(vertical) do
 roadZ(x,-920,920,(i==2 or i==3) and 32 or 23)
end

local function signal(x,z,rot)
 local m=folder("TrafficSignal")
 local root=CFrame.new(x,0,z)*CFrame.Angles(0,rot,0)

 local function q(name,px,py,pz,sx,sy,sz,color)
  local p=block(m,name,0,0,0,sx,sy,sz,color)
  p.CFrame=root*CFrame.new(px,py,pz)
  return p
 end

 q("Pole",0,6,0,.4,12,.4,C.steel)
 q("Arm",2.5,11.5,0,5,.25,.25,C.steel)
 q("SignalBox",4.8,10.5,0,1.3,3.7,1.1,C.dark)

 for i,color in ipairs({
  C.red,C.yellow,Color3.fromRGB(42,112,58)
 }) do
  local lens=q("Light",4.8,11.7-(i-1)*1.1,-.62,
   .7,.7,.15,color)
  lens.Shape=Enum.PartType.Ball
  if i==1 then lens.Material=Enum.Material.Neon end
 end
end

for _,x in ipairs(vertical) do
 for _,z in ipairs(horizontal) do
  block(roads,"Intersection",x,.17,z,
   32,.2,32,C.asphalt,Enum.Material.Asphalt)

  for _,side in ipairs({-1,1}) do
   for k=-6,6 do
    block(roads,"Crosswalk",x+k*2.1,.29,
     z+side*21,1.2,.03,5,C.white)

    block(roads,"Crosswalk",
     x+side*21,.29,z+k*2.1,
     5,.03,1.2,C.white)
   end
  end

  signal(x+19,z+19,0)
  signal(x-19,z-19,math.pi)
 end
end

-- ================================
-- DIFFERENT BUILDING ARCHETYPES
-- ================================

local function windows(m,x,z,w,h,d,floors,style)
 local count=math.max(2,math.floor(w/9))
 local floorHeight=h/floors

 for f=2,floors do
  local y=(f-.5)*floorHeight+.5

  for k=1,count do
   local xx=x+(k-(count+1)/2)*w/(count+.35)

   local glass=block(m,"Window",xx,y,z-d/2-.15,
    math.min(5,w/(count+1)),4.7,.15,
    C.glass,Enum.Material.Glass)

   glass.Transparency=.2

   if style~="GlassTower" then
    block(m,"WindowSill",xx,y-2.6,z-d/2-.4,
     math.min(6,w/(count+1)+.5),.25,.8,C.concrete)
   end
  end
 end
end

local function building(x,z,w,d,style,id)
 totalBuildings+=1

 local m=folder("B_"..id.."_"..style)
 local color=wallColors[id%#wallColors+1]
 local floors=3

 if style=="GlassTower" then
  floors=rng:NextInteger(13,24)
 elseif style=="Apartment" then
  floors=rng:NextInteger(5,9)
 elseif style=="Hotel" then
  floors=rng:NextInteger(6,11)
 elseif style=="Warehouse" then
  floors=rng:NextInteger(2,4)
 elseif style=="Shop" then
  floors=rng:NextInteger(1,3)
 elseif style=="Motel" then
  floors=2
 elseif style=="Villa" then
  floors=rng:NextInteger(2,3)
 end

 local h=floors*8
 local front=z-d/2-.2

 if style=="GlassTower" then
  color=Color3.fromRGB(84,106,119)
 end

 block(m,"Structure",x,h/2+.6,z,w,h,d,color,
  Enum.Material.Concrete)

 block(m,"Base",x,.7,z,w+.5,1.4,d+.5,C.concrete)

 windows(m,x,z,w,h,d,floors,style)

 if style=="Villa" then
  -- Terraces and contrasting flat roof
  block(m,"FlatRoof",x,h+.5,z,
   w+2,1,d+2,C.dark)

  block(m,"EntrancePorch",x,2,front-4,
   w*.4,.6,7,C.concrete)

  block(m,"Door",x,3.5,front-.4,
   3,6,.25,C.bark)

  block(m,"Balcony",x,h*.55,front-2,
   w*.6,.35,4,C.concrete)

  block(m,"BalconyGlass",x,h*.55+1.6,front-4,
   w*.6,2.5,.16,C.glass,Enum.Material.Glass)

  -- Backyard pool
  local poolZ=z+d/2+13

  block(m,"PoolBorder",x,.6,poolZ,
   w*.65,.5,15,C.white)

  local pool=block(m,"SwimmingPool",x,.9,poolZ,
   w*.65-2,.12,13,C.water,Enum.Material.Glass)
  pool.Transparency=.18

 elseif style=="GlassTower" then
  block(m,"Setback",x,h+4,z,
   w*.65,7,d*.65,C.glass,Enum.Material.Glass)

  block(m,"RoofAntenna",x,h+13,z,
   .5,11,.5,C.steel)

 elseif style=="Motel" then
  block(m,"ExteriorWalkway",x,h*.5,front-3,
   w,.4,5,C.concrete)

  for k=-2,2 do
   block(m,"MotelDoor",x+k*w*.16,4,front-.4,
    3,6,.2,C.bark)
  end

  sign(m,"SUNSET MOTEL",x,7,front-1,w*.75)

 elseif style=="Warehouse" then
  for k=-1,1 do
   block(m,"LoadingBay",x+k*w*.26,4,front-.3,
    w*.21,6,.2,C.dark)
  end

  block(m,"IndustrialRoof",x,h+1,z,
   w+1,1,d+1,C.steel)

 elseif style=="Shop" then
  sign(m,({
   "BURGER SHOP","SURF STORE",
   "MINI MARKET","TATTOO STUDIO",
   "COFFEE SHOP","LIQUOR STORE"
  })[id%6+1],x,7,front-1,w-2)

  block(m,"Storefront",x,3.5,front-.4,
   w*.7,5.5,.15,C.glass,Enum.Material.Glass)

  block(m,"Awning",x,8,front-2,
   w-1,.3,4,C.red)

 else
  block(m,"Roof",x,h+.5,z,
   w+1,1,d+1,C.dark)

  for k=1,2 do
   block(m,"RoofAC",x-6+k*4,h+2,z+3,
    3,2,3,C.steel)
  end

  if style=="Apartment" then
   for f=2,floors,2 do
    block(m,"FireEscape",x+w*.3,
     f*8,front-2,5,.25,4,C.steel)
   end
  end
 end
end

-- ================================
-- BEACH AND PROMENADE
-- ================================

local function beach()
 local m=folder("VESPUCCI_STYLE_BEACH")

 block(m,"BeachSand",-900,.45,0,
  340,.3,1700,C.sand,Enum.Material.Sand)

 local ocean=block(m,"Ocean",-1100,.15,0,
  180,.2,1700,C.water,Enum.Material.Glass)
 ocean.Transparency=.18

 block(m,"Promenade",-770,.75,0,
  26,.35,1600,C.concrete)

 for z=-760,760,75 do
  palm(-735,z,rng:NextNumber(15,23))
  bench(-765,z+20)

  if z%2==0 then lamp(-760,z) end
 end

 for z=-600,600,240 do
  local tower=folder("LifeguardTower")

  block(tower,"Cabin",-925,8,z,
   12,6,10,C.white)

  block(tower,"Roof",-925,11.5,z,
   15,1,13,C.red)

  for _,dx in ipairs({-4,4}) do
   for _,dz in ipairs({-3,3}) do
    block(tower,"Leg",-925+dx,3.5,z+dz,
     .6,7,.6,C.bark)
   end
  end
 end
end

-- ================================
-- BIG LANDSCAPED PARK
-- ================================

local function park(cx,cz,w,d)
 local m=folder("MIRROR_PARK")

 block(m,"Lawn",cx,.55,cz,
  w,.2,d,C.grass,Enum.Material.Grass)

 local function path(a,b,width)
  local delta=b-a
  local mid=(a+b)*.5
  local p=block(m,"CurvingPath",
   mid.X,.75,mid.Z,width,.12,delta.Magnitude,C.sand)

  p.CFrame=CFrame.lookAt(
   Vector3.new(mid.X,.75,mid.Z),
   Vector3.new(b.X,.75,b.Z))
 end

 -- Curved paths through a series of points
 for route=1,3 do
  local points={}

  for k=0,12 do
   local x=cx-w*.45+k*w*.9/12
   local z=cz+(route-2)*d*.24+
    math.sin(k*.7+route)*d*.055

   table.insert(points,Vector3.new(x,0,z))
  end

  for k=1,#points-1 do
   path(points[k],points[k+1],4.5)
  end
 end

 -- Lake
 local lx=cx-w*.18
 local lz=cz+d*.15

 block(m,"LakeShore",lx,.65,lz,
  w*.34,.3,d*.38,C.stone)

 local lake=block(m,"Lake",lx,.86,lz,
  w*.32,.1,d*.36,C.water,Enum.Material.Glass)
 lake.Transparency=.15

 for k=1,32 do
  local a=k*math.pi/16

  local px=lx+math.cos(a)*w*.17
  local pz=lz+math.sin(a)*d*.19

  ball(m,"LakeRock",px,.85,pz,
   2,1.5,2,C.stone)
 end

 -- Wooden bridge
 block(m,"Bridge",lx,1.4,lz,
  7,.5,d*.42,C.bark,Enum.Material.Wood)

 for _,side in ipairs({-1,1}) do
  block(m,"BridgeRail",lx+side*3.5,2.7,lz,
   .25,2,d*.42,C.bark)
 end

 -- Gazebo
 local gx=cx+w*.28
 local gz=cz-d*.22

 block(m,"GazeboDeck",gx,.9,gz,
  20,.4,20,C.bark)

 block(m,"GazeboRoof",gx,8,gz,
  23,.8,23,C.bark)

 for _,dx in ipairs({-9,9}) do
  for _,dz in ipairs({-9,9}) do
   block(m,"GazeboPost",gx+dx,4,gz+dz,
    .5,7,.5,C.bark)
  end
 end

 -- Trees deliberately placed irregularly
 for k=1,90 do
  local x=cx+rng:NextNumber(-w*.45,w*.45)
  local z=cz+rng:NextNumber(-d*.45,d*.45)

  if math.abs(x-lx)>w*.2
   or math.abs(z-lz)>d*.23 then
   tree(x,z,rng:NextNumber(.7,1.5))
  end
 end

 for k=1,30 do
  local x=cx+rng:NextNumber(-w*.42,w*.42)
  local z=cz+rng:NextNumber(-d*.42,d*.42)

  local color=({
   Color3.fromRGB(190,70,92),
   Color3.fromRGB(220,175,73),
   Color3.fromRGB(157,101,181)
  })[k%3+1]

  block(m,"FlowerBed",x,.8,z,
   rng:NextNumber(3,8),.3,4,color)
 end

 for k=1,15 do
  bench(
   cx+rng:NextNumber(-w*.4,w*.4),
   cz+rng:NextNumber(-d*.4,d*.4)
  )
 end
end

-- ================================
-- CONCRETE SKATEPARK
-- ================================

local function skatepark(cx,cz)
 local m=folder("VESPUCCI_SKATEPARK")

 block(m,"SkateConcrete",cx,.55,cz,
  160,.3,135,C.concrete,Enum.Material.Concrete)

 -- Two opposed bank ramps
 slope(m,"BankRampA",cx-54,2.5,cz-34,
  25,4,36,C.concrete,0)

 slope(m,"BankRampB",cx+54,2.5,cz+34,
  25,4,36,C.concrete,math.pi)

 -- Funbox and sloped entry/exit
 block(m,"FunboxDeck",cx,3.5,cz,
  22,1,20,C.concrete)

 slope(m,"FunboxEntry",cx-20,2.5,cz,
  18,3.5,20,C.concrete,0)

 slope(m,"FunboxExit",cx+20,2.5,cz,
  18,3.5,20,C.concrete,math.pi)

 -- Stair set
 for k=1,7 do
  block(m,"SkateStair",
   cx+36,1+k*.43,cz-28+k*1.6,
   12,.28,2,C.concrete)
 end

 line(m,"StairRail",
  Vector3.new(cx+36,2.3,cz-29),
  Vector3.new(cx+36,5.4,cz-16),
  .2,C.steel)

 -- Flat grind rail
 line(m,"GrindRail",
  Vector3.new(cx-45,2.2,cz+13),
  Vector3.new(cx-10,2.2,cz+13),
  .2,C.steel)

 for _,dx in ipairs({-39,-17}) do
  block(m,"RailPost",cx+dx,1.5,cz+13,
   .2,1.5,.2,C.steel)
 end

 -- Concrete ledge
 block(m,"GrindLedge",cx+36,1.3,cz+15,
  30,1.3,6,C.stone)

 block(m,"MetalCoping",cx+36,2,cz+12,
  30,.2,.2,C.steel)

 -- Bowl with angled banks
 local bx=cx-38
 local bz=cz+36

 block(m,"BowlFlat",bx,.75,bz,
  36,.2,27,C.concrete)

 for k=1,5 do
  slope(m,"BowlBankNorth",
   bx,1+k*.48,bz-16-k*2,
   36,.9,4,C.concrete,0)

  slope(m,"BowlBankSouth",
   bx,1+k*.48,bz+16+k*2,
   36,.9,4,C.concrete,math.pi)
 end

 for k=-2,2 do
  bench(cx+k*12,cz+61)
 end

 sign(m,"VESPUCCI SKATE PARK",
  cx,3,cz-65,35)
end

-- ================================
-- DISTRICT PLACEMENT
-- ================================

local id=0

local function place(style,x,z,w,d)
 id+=1
 building(x,z,w,d,style,id)
end

-- Downtown: towers and offices, irregular heights
for i=1,24 do
 local x=rng:NextNumber(-160,220)
 local z=rng:NextNumber(-230,30)

 -- Keep buildings away from main roads
 if math.abs(x+250)>55
  and math.abs(x-300)>55
  and math.abs(z+320)>55
  and math.abs(z-120)>55 then

  place(
   i%4==0 and "Hotel" or "GlassTower",
   x,z,
   rng:NextNumber(26,42),
   rng:NextNumber(28,45)
  )
 end
end

-- Residential villas with swimming pools
for row=1,4 do
 for col=1,6 do
  local x=390+col*65
  local z=570+row*66

  place("Villa",x,z,
   rng:NextNumber(28,38),
   rng:NextNumber(27,36))
 end
end

-- Industrial district
for row=1,3 do
 for col=1,6 do
  place("Warehouse",
   350+col*78,
   -780+row*78,
   rng:NextNumber(45,60),
   rng:NextNumber(40,60))
 end
end

-- Commercial strip
for col=1,14 do
 place(col%5==0 and "Motel" or "Shop",
  -660+col*47,
  370,
  rng:NextNumber(28,38),
  rng:NextNumber(30,39))
end

-- Older apartments
for row=1,3 do
 for col=1,8 do
  place("Apartment",
   -600+col*65,
   -580+row*70,
   rng:NextNumber(31,42),
   rng:NextNumber(35,44))
 end
end

-- Separate landmark areas
beach()
park(565,330,380,300)
skatepark(-570,600)

-- Palm-lined coastal boulevard
for z=-780,780,90 do
 palm(-710,z)
 lamp(-690,z+25)
end

-- Some trees in the suburbs
for k=1,45 do
 local x=rng:NextNumber(390,880)
 local z=rng:NextNumber(590,900)

 if math.abs(x-850)>25 then
  tree(x,z,rng:NextNumber(.65,1.1))
 end
end

-- Lighting
L.ClockTime=17
L.Brightness=2.3
L.ShadowSoftness=.3
L.EnvironmentDiffuseScale=.7
L.EnvironmentSpecularScale=.8

local atmosphere=L:FindFirstChild("LSV7_Atmosphere")
if not atmosphere then
 atmosphere=Instance.new("Atmosphere")
 atmosphere.Name="LSV7_Atmosphere"
 atmosphere.Parent=L
end

atmosphere.Density=.16
atmosphere.Haze=.65

local color=L:FindFirstChild("LSV7_Color")
if not color then
 color=Instance.new("ColorCorrectionEffect")
 color.Name="LSV7_Color"
 color.Parent=L
end

color.Contrast=.08
color.Saturation=-.05

return "LOS SANTOS V7: "..totalBuildings..
 " buildings, 16 main intersections, "..
 "beach, park, skatepark, villas, downtown, "..
 "industrial district. NO CARS. NO PEOPLE."
`;

async function main() {
  console.log('Connecting to Roblox Studio...');

  await client.connect(new StdioClientTransport({
    command: 'cmd.exe',
    args: ['/c', 'mcp.bat'],
    cwd: join(process.env.LOCALAPPDATA, 'Roblox'),
    stderr: 'inherit'
  }));

  const response = await client.callTool({
    name: 'list_roblox_studios',
    arguments: {}
  });

  if (response.isError) {
    throw new Error(JSON.stringify(response.content));
  }

  const raw = (response.content || [])
    .filter(item => item.type === 'text')
    .map(item => item.text)
    .join('\n');

  const studios = JSON.parse(raw).studios;

  if (!Array.isArray(studios) || !studios.length) {
    throw new Error('Open Roblox Studio and enable MCP.');
  }

  for (const [index, studio] of studios.entries()) {
    console.log(`${index + 1}. ${studio.name || 'Roblox Studio'} (ID: ${studio.id})`);
  }

  let selectedStudio = studios[0];
  if (studios.length > 1) {
    const requestedId = (await rl.question('Enter the exact Studio ID to use: ')).trim();
    selectedStudio = studios.find(studio => String(studio.id) === requestedId);
    if (!selectedStudio) throw new Error('Studio ID not found. Nothing was changed.');
  }

  console.log('Selected Studio:', selectedStudio.name || selectedStudio.id);
  console.log('Project: LOS SANTOS V7');
  console.log('This replaces an existing LOS_SANTOS_V7 model and updates Lighting settings.');
  console.log('Cars: 0 | Pedestrians: 0');

  const answer = await rl.question(
    'Continue in this Studio session? Type YES: '
  );

  if (answer.trim() !== 'YES') {
    console.log('Cancelled. Nothing was sent to Roblox Studio.');
    return;
  }

  console.log('Building Los Santos V7...');

  const result = await client.callTool({
    name: 'execute_luau',
    arguments: {
      studio_id: selectedStudio.id,
      datamodel_type: 'Edit',
      code: LUAU
    }
  });

  for (const item of result.content || []) {
    if (item.type === 'text') {
      console.log(item.text);
    }
  }

  if (result.isError) {
    throw new Error('Roblox execution failed.');
  }

  console.log('Finished. Workspace > LOS_SANTOS_V7');
}

try {
  await main();
} catch (error) {
  console.error('ERROR:', error.message);
  process.exitCode = 1;
} finally {
  await client.close().catch(() => {});
  rl.close();
}
