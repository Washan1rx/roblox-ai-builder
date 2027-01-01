import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { join } from 'node:path';
import { createInterface } from 'node:readline/promises';
import { stdin, stdout } from 'node:process';

const rl = createInterface({ input: stdin, output: stdout });

const LUAU = String.raw`
local W=game:GetService("Workspace")
local AS=game:GetService("AssetService")
local name="LOS_SANTOS_HYPERCAR"
local car=Instance.new("Model")
car.Name=name.."_BUILD"
local red=Color3.fromRGB(202,18,35)
local dark=Color3.fromRGB(17,19,23)
local carbon=Color3.fromRGB(35,38,43)
local glass=Color3.fromRGB(29,54,70)
local alloy=Color3.fromRGB(145,151,158)
local white=Color3.fromRGB(235,245,255)
local base=CFrame.new(-520,0.3,120)*CFrame.Angles(0,math.rad(90),0)
local function p(n,pos,size,col,mat)
 local x=Instance.new("Part");x.Name=n;x.Size=size;x.CFrame=base*CFrame.new(pos)
 x.Color=col;x.Material=mat or Enum.Material.SmoothPlastic
 x.Anchored=true;x.CanCollide=false;x.Parent=car;return x
end
local function line(n,a,b,w,col,mat)
 local d=b-a;local x=p(n,(a+b)/2,Vector3.new(w,w,d.Magnitude),col,mat)
 x.CFrame=base*CFrame.lookAt((a+b)/2,b)
 return x
end
local function wheel(side,z)
 local x=side*3.68;local y=1.64
 local function disk(n,offset,diam,thick,col,mat)
  local q=p(n,Vector3.new(x+side*offset,y,z),Vector3.new(thick,diam,diam),col,mat)
  q.Shape=Enum.PartType.Cylinder;return q
 end
 disk("Tire",0,3.0,.9,dark,Enum.Material.Rubber)
 disk("WheelRim",.47,2.22,.10,alloy,Enum.Material.Metal)
 disk("RimRecess",.54,1.91,.10,dark,Enum.Material.Metal)
 for i=0,9 do
  local a=i*math.pi/5
  line("ForgedSpoke",Vector3.new(x+side*.64,y+math.cos(a)*.18,z+math.sin(a)*.18),
  Vector3.new(x+side*.64,y+math.cos(a)*.95,z+math.sin(a)*.95),.12,alloy,Enum.Material.Metal)
 end
 disk("CenterLock",.70,.38,.13,alloy,Enum.Material.Metal)
end
-- Cross-sectional watertight procedural body. No uploaded meshes.
local function meshBody()
 local em=assert(AS:CreateEditableMesh(),"EditableMesh unavailable")
 local s={
 {-8.45,2.6,1.3,1.85,1.95},{-7.8,3.15,1.25,2.0,2.18},
 {-6.8,3.45,1.22,2.32,2.51},{-5.7,3.55,1.22,2.5,2.73},
 {-4.4,3.43,1.22,2.68,2.88},{-3.0,3.30,1.22,2.66,2.85},
 {-1.0,3.30,1.22,2.6,2.77},{1.2,3.40,1.22,2.65,2.82},
 {3.0,3.65,1.22,2.8,3.04},{4.5,3.80,1.22,2.92,3.18},
 {5.8,3.80,1.22,2.92,3.18},{7.3,3.46,1.24,2.7,2.9},
 {8.35,3.1,1.3,2.32,2.5}}
 local rings={}
 for _,v in ipairs(s) do
  local z,w,bot,shoulder,top=table.unpack(v)
  local points={
   Vector3.new(-w,bot,z),Vector3.new(w,bot,z),
   Vector3.new(w,shoulder,z),Vector3.new(w*.72,top,z),
   Vector3.new(0,top+.05,z),Vector3.new(-w*.72,top,z),
   Vector3.new(-w,shoulder,z)}
  local ring={}
  for _,point in ipairs(points) do table.insert(ring,em:AddVertex(point)) end
  table.insert(rings,ring)
 end
 for k=1,#rings-1 do
  local a,b=rings[k],rings[k+1]
  for j=1,7 do
   local q=j%7+1
   em:AddTriangle(a[j],a[q],b[j])
   em:AddTriangle(a[q],b[q],b[j])
  end
 end
 for j=2,6 do
  em:AddTriangle(rings[1][1],rings[1][j+1],rings[1][j])
  local e=rings[#rings]
  em:AddTriangle(e[1],e[j],e[j+1])
 end
 local mesh=AS:CreateMeshPartAsync(Content.fromObject(em),
  {CollisionFidelity=Enum.CollisionFidelity.Box})
 mesh.Name="ProceduralBody";mesh.Color=red;mesh.Material=Enum.Material.SmoothPlastic
 mesh.Anchored=true;mesh.CanCollide=false;mesh.CFrame=base;mesh.Parent=car
 em:Destroy()
 return mesh
end
local function build()
 local body=meshBody()
 car.PrimaryPart=body
 for _,side in ipairs({-1,1}) do
  wheel(side,-5.55);wheel(side,5.45)
  p("SideAirIntake",Vector3.new(side*3.72,2.36,2.85),Vector3.new(.12,.68,1.8),dark)
  p("DoorSill",Vector3.new(side*3.52,1.31,-.25),Vector3.new(.26,.16,5.1),carbon)
  p("Mirror",Vector3.new(side*3.3,3.35,-2.55),Vector3.new(.55,.21,.43),red)
  p("RearWingMount",Vector3.new(side*2.3,3.52,6.9),Vector3.new(.19,.9,.24),carbon)
  local x=side*2.45
  line("YHeadlightA",Vector3.new(x-side*.48,2.3,-8.01),Vector3.new(x,2.47,-7.84),.09,white,Enum.Material.Neon)
  line("YHeadlightB",Vector3.new(x,2.47,-7.84),Vector3.new(x+side*.48,2.25,-7.8),.09,white,Enum.Material.Neon)
  line("YHeadlightStem",Vector3.new(x,2.47,-7.84),Vector3.new(x,2.13,-8.03),.09,white,Enum.Material.Neon)
  p("RearLight",Vector3.new(side*2.4,2.75,8.34),Vector3.new(1.8,.11,.08),red,Enum.Material.Neon)
  local g=p("SideGlass",Vector3.new(side*2.22,3.66,.2),Vector3.new(.08,.8,3.15),glass,Enum.Material.Glass)
  g.Transparency=.17
  line("A_Pillar",Vector3.new(side*2.65,2.96,-3.8),Vector3.new(side*2.13,4.34,-1.32),.11,carbon)
  line("C_Pillar",Vector3.new(side*2.12,4.32,1.6),Vector3.new(side*2.77,3.02,3.6),.14,carbon)
 end
 local windshield=p("Windshield",Vector3.new(0,3.57,-2.63),Vector3.new(4.5,.09,2.72),glass,Enum.Material.Glass)
 windshield.CFrame=base*CFrame.new(0,3.57,-2.63)*CFrame.Angles(math.rad(-32),0,0)
 windshield.Transparency=.17
 p("Roof",Vector3.new(0,4.38,.15),Vector3.new(4.24,.13,2.85),carbon)
 p("FrontSplitter",Vector3.new(0,1.3,-8.47),Vector3.new(6.65,.12,.68),carbon)
 p("RearDiffuser",Vector3.new(0,1.3,8.3),Vector3.new(7.05,.16,.7),carbon)
 p("RearWing",Vector3.new(0,4.07,7.04),Vector3.new(7.3,.15,1.0),carbon)
 for i=-3,3 do p("EngineVent",Vector3.new(i*.62,3.3,5.7),Vector3.new(.3,.07,1.55),dark) end
end
local ok,err=pcall(build)
if not ok then car:Destroy();error("HYPERCAR BUILD FAILED: "..tostring(err)) end
local old=W:FindFirstChild(name)
if old then old:Destroy() end
local old2=W:FindFirstChild("LOS_SANTOS_SUPERCAR")
if old2 then old2:Destroy() end
car.Name=name;car.Parent=W
print("HYPERCAR CREATED:",car:GetFullName())
`;

const client = new Client({name:'hypercar-builder',version:'1.0.0'});
try {
  await client.connect(new StdioClientTransport({
    command:'cmd.exe',
    args:['/c','mcp.bat'],
    cwd:join(process.env.LOCALAPPDATA,'Roblox'),
    stderr:'inherit'
  }));
  const result=await client.callTool({name:'list_roblox_studios',arguments:{}});
  const raw=(result.content||[]).filter(x=>x.type==='text').map(x=>x.text).join('\n');
  console.log('MCP Studio response:', raw || '(empty)');
  let parsed;
  try { parsed=JSON.parse(raw); } catch {
    throw new Error('MCP returned no valid Studio list. Ensure a place is open in Edit mode; restart Studio and try again. Raw response: '+JSON.stringify(raw));
  }
  const studios=parsed?.studios;
  if(!Array.isArray(studios)||!studios.length) throw new Error('No connected Studio sessions. Check MCP panel and open place in Edit mode.');

  for (const [index, studio] of studios.entries()) {
    console.log(`${index + 1}. ${studio.name || 'Roblox Studio'} (ID: ${studio.id})`);
  }

  let selectedStudio=studios[0];
  if(studios.length>1) {
    const requestedId=(await rl.question('Enter the exact Studio ID to use: ')).trim();
    selectedStudio=studios.find(studio=>String(studio.id)===requestedId);
    if(!selectedStudio) throw new Error('Studio ID not found. Nothing was sent to Roblox Studio.');
  }

  console.log('Selected Studio:',selectedStudio.name || selectedStudio.id);
  console.log('This replaces existing LOS_SANTOS_HYPERCAR and LOS_SANTOS_SUPERCAR models in Workspace.');
  const confirmation=(await rl.question('Generate the hypercar in this Studio session? Type YES: ')).trim();
  if(confirmation!=='YES') {
    console.log('Cancelled. Nothing was sent to Roblox Studio.');
  } else {
    const output=await client.callTool({name:'execute_luau',arguments:{
      studio_id:selectedStudio.id,datamodel_type:'Edit',code:LUAU
    }});
    console.log('Studio execution response:', JSON.stringify(output, null, 2));
    if(output.isError) {
      console.error('Studio reported an execution error.');
      process.exitCode=1;
    } else {
      console.log('MCP request finished. Verify the car in Workspace; a nil response alone does not confirm success.');
    }
  }
} catch(err) {
  console.error('Hypercar builder failed:',err.message);
  process.exitCode=1;
} finally {
  await client.close().catch(()=>{});
  rl.close();
}
