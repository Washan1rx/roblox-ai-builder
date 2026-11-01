import pathlib
out=pathlib.Path('outputs/YZ250_DRIVE_14')
def literal(s):
 assert ']====]' not in s
 return '[====['+s+']====]'
code='''-- Run once in Studio Command Bar in Edit mode. Keeps version 13 in ServerStorage.
assert(not workspace:FindFirstChild('YZ250_DRIVE_14'),'Drive version 14 already exists')
local source=workspace:FindFirstChild('YZ250_SUPERMOTO_CONTROLS_REPAIR_12')
assert(source and source:FindFirstChild('R09_FRONT_ROAD_TIRE'),'Static version 12/13 missing')
local bike=source:Clone();bike.Name='YZ250_DRIVE_14'
local parts={};for _,p in bike:GetDescendants() do if p:IsA('BasePart') then p.Anchored=true;table.insert(parts,p) end end
local old=bike:FindFirstChild('YZ250_StaticWelds');if old then old:Destroy() end
local front=bike.R09_FRONT_ROAD_TIRE;local rear=bike.R09_REAR_ROAD_TIRE
local mid=(front.Position+rear.Position)/2
local dir=Vector3.new(front.Position.X-rear.Position.X,0,front.Position.Z-rear.Position.Z).Unit
local chassis=Instance.new('Part');chassis.Name='Chassis';chassis.Size=Vector3.new(0.95,1.35,(front.Position-rear.Position).Magnitude*0.78)
chassis.CFrame=CFrame.lookAt(mid+Vector3.new(0,1.35,0),mid+Vector3.new(0,1.35,0)+dir)
chassis.Transparency=1;chassis.Anchored=true;chassis.CanCollide=true;chassis.CanTouch=false
chassis.CustomPhysicalProperties=PhysicalProperties.new(4,0.4,0,100,100);chassis.RootPriority=127;chassis.Parent=bike
local folder=Instance.new('Folder');folder.Name='Physics';folder.Parent=bike
local function weld(a,b,parent)
 local w=Instance.new('WeldConstraint');w.Part0=a;w.Part1=b;w.Parent=parent or folder
end
local function wheel(name,tire)
 local hub=Instance.new('Part');hub.Name=name;hub.Size=Vector3.new(0.2,0.2,0.2)
 hub.CFrame=CFrame.new(tire.Position)*chassis.CFrame.Rotation;hub.Transparency=1;hub.Anchored=true;hub.Massless=true
 hub.CanCollide=false;hub.CanTouch=false;hub.CanQuery=false;hub.Parent=folder
 local motor=Instance.new('Motor6D');motor.Name='WheelMotor';motor.Part0=chassis;motor.Part1=hub
 motor.C0=chassis.CFrame:ToObjectSpace(hub.CFrame);motor.Parent=hub;hub:SetAttribute('BaseC0',motor.C0)
 local radius=math.max(tire.Size.X,tire.Size.Y)/2;hub:SetAttribute('Radius',radius);hub:SetAttribute('RayRest',radius+0.7)
 local contact=Instance.new('Attachment');contact.Name='Contact';contact.Position=chassis.CFrame:PointToObjectSpace(tire.Position+Vector3.new(0,0.7,0));contact.Parent=chassis
 -- ObjectValue gives the wheel a stable reference to its chassis-mounted force point.
 local ref=Instance.new('ObjectValue');ref.Name='ContactReference';ref.Value=contact;ref.Parent=hub
 local spring=Instance.new('VectorForce');spring.Name='Spring';spring.Attachment0=contact;spring.RelativeTo=Enum.ActuatorRelativeTo.World;spring.ApplyAtCenterOfMass=false;spring.Parent=hub
 local collider=Instance.new('Part');collider.Name=name..'WheelCollision';collider.Shape=Enum.PartType.Cylinder
 collider.Size=Vector3.new(tire.Size.Z,2*radius,2*radius);collider.CFrame=hub.CFrame
 collider.Transparency=1;collider.Anchored=true;collider.Massless=true;collider.CanTouch=false
 collider.CustomPhysicalProperties=PhysicalProperties.new(0.01,0,0,100,100);collider.Parent=folder;weld(chassis,collider)
 return hub
end
local frontHub=wheel('Front',front);local rearHub=wheel('Rear',rear)
local groups={front=0,rear=0,body=0}
for _,p in parts do
 p.Massless=true;p.RootPriority=0;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false
 if p:IsA('MeshPart') then p.RenderFidelity=Enum.RenderFidelity.Automatic end
 local n=p.Name
 local rotating=(n:match('^SM06_') or n:match('^R04_') or n:match('^D05_')) and not n:find('AXLE') and not n:find('COLLAR')
 rotating=rotating or (n:match('^R09_') and (n:find('ROAD_TIRE') or n:find('BEAD_LINE')))
 local isRearSprocket=n:match('^C10_SPROCKET_') or n=='C10_REAR_44T_SPROCKET'
 if rotating and n:find('FRONT') then weld(frontHub,p);groups.front+=1
 elseif (rotating and n:find('REAR')) or isRearSprocket then weld(rearHub,p);groups.rear+=1
 else weld(chassis,p);groups.body+=1 end
end
local seat=Instance.new('VehicleSeat');seat.Name='DriverSeat';seat.Size=Vector3.new(1.05,0.3,1.45)
local seatPos=bike.Seat_Regular.Position+Vector3.new(0,0.35,0)
seat.CFrame=CFrame.lookAt(seatPos,seatPos+dir);seat.Transparency=1;seat.Anchored=true;seat.Massless=true
seat.CanCollide=false;seat.CanTouch=false;seat.CanQuery=false;seat.HeadsUpDisplay=false;seat.MaxSpeed=0;seat.Torque=0;seat.TurnSpeed=0;seat.Parent=bike;weld(chassis,seat)
local prompt=Instance.new('ProximityPrompt');prompt.Name='Mount';prompt.ActionText='Сесть';prompt.ObjectText='Yamaha YZ250';prompt.KeyboardKeyCode=Enum.KeyCode.E;prompt.MaxActivationDistance=10;prompt.RequiresLineOfSight=false;prompt.Parent=seat
local center=Instance.new('Attachment');center.Name='Center';center.Parent=chassis
local traction=Instance.new('VectorForce');traction.Name='Traction';traction.Attachment0=center;traction.RelativeTo=Enum.ActuatorRelativeTo.World;traction.ApplyAtCenterOfMass=true;traction.Parent=chassis
local balance=Instance.new('AlignOrientation');balance.Name='Balance';balance.Attachment0=center;balance.Mode=Enum.OrientationAlignmentMode.OneAttachment
balance.RigidityEnabled=false;balance.Responsiveness=16;balance.MaxAngularVelocity=6;balance.CFrame=chassis.CFrame.Rotation;balance.MaxTorque=100000;balance.Parent=chassis
local remote=Instance.new('RemoteEvent');remote.Name='DriveInput';remote.Parent=bike
local config=Instance.new('ModuleScript');config.Name='Config';config.Source=CONFIG_SOURCE;config.Parent=bike
local controller=Instance.new('Script');controller.Name='DriveController';controller.Source=SERVER_SOURCE;controller.Parent=bike
local scripts=game.StarterPlayer.StarterPlayerScripts
local existing=scripts:FindFirstChild('YZ250_DriveInput');assert(not existing,'YZ250 input script already exists')
local client=Instance.new('LocalScript');client.Name='YZ250_DriveInput';client.Source=CLIENT_SOURCE;client.Parent=scripts
bike.PrimaryPart=chassis;bike:SetAttribute('YZ250_DriveVersion',14);bike:SetAttribute('Wheelbase',(front.Position-rear.Position).Magnitude)
bike:SetAttribute('YZ250_AssemblyMode','Raycast suspension with assisted balance');bike:SetAttribute('SpeedKmh',0)
local backups=game.ServerStorage:FindFirstChild('YZ250_Backups');if not backups then backups=Instance.new('Folder');backups.Name='YZ250_Backups';backups.Parent=game.ServerStorage end
source.Name='YZ250_STATIC_BEFORE_DRIVE_14';source.Parent=backups
bike.Parent=workspace
for _,p in bike:GetDescendants() do if p:IsA('BasePart') then p.Anchored=false end end
game.Selection:Set({bike})
return game.HttpService:JSONEncode({installed=true,visual_parts=#parts,wheel_groups=groups,wheelbase=bike:GetAttribute('Wheelbase'),backup=source:GetFullName()})
'''
for marker,file in [('CONFIG_SOURCE','Config.luau'),('SERVER_SOURCE','Controller.server.luau'),('CLIENT_SOURCE','Input.client.luau')]:
 code=code.replace(marker,literal((out/file).read_text(encoding='utf-8')))
(out/'INSTALL_DRIVE_14.luau').write_text(code,encoding='utf-8')
print('Installer assembled')
