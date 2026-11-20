-- One-time installer for the existing YZ250. Run in Studio Edit mode.
local RunService=game:GetService("RunService")
assert(not RunService:IsRunning(),"Stop the play test before installing.")
local bike=workspace:FindFirstChild("YZ250_DRIVE_14")
assert(bike and bike:FindFirstChild("Physics"),"Open the existing YZ250 place.")
assert(not bike:GetAttribute("ConstraintBikeVersion"),"This bike already has the constraint rig.")
local storage=game:GetService("ServerStorage")
local backup=Instance.new("Folder")
backup.Name="YZ250_PhysicsBackup_"..os.time()
backup.Parent=storage
local original=bike:Clone()
original.Name="OriginalMotorcycle"
original.Parent=backup
local oldCode=Instance.new("Folder");oldCode.Name="OriginalScripts";oldCode.Parent=backup
for _,name in {"YZ250_DriveInput","YZ250_SmoothWheels","YZ250_RearContact"} do
 local old=game.StarterPlayer.StarterPlayerScripts:FindFirstChild(name)
 if old then old.Enabled=false;old.Parent=oldCode end
end
local oldController=bike:FindFirstChild("DriveController")
if oldController then oldController.Enabled=false;oldController.Parent=oldCode end
local cfg=require(bike.BikeConfig)
local rig=bike.Physics
local mechanics=Instance.new("Folder");mechanics.Name="Mechanics";mechanics.Parent=rig
local oldJoints=Instance.new("Folder");oldJoints.Name="OriginalJoints";oldJoints.Parent=backup
for _,v in bike:GetDescendants() do
 if v:IsA("Motor6D") and (v.Name=="WheelMotor" or v.Name=="SteeringMotor" or v.Name=="ForkMotor" or v.Name=="SwingMotor") then
  v.Parent=oldJoints
 elseif v:IsA("VectorForce") then
  v.Force=Vector3.zero;v.Enabled=false
 elseif v:IsA("AlignOrientation") then v.Enabled=false end
end
for _,p in bike:GetDescendants() do
 if p:IsA("BasePart") then
  p.Anchored=false;p.CanCollide=false;p.Massless=true
 end
end

local function rootMass(part,mass)
 part.Massless=false
 part.RootPriority=127
 part.CustomPhysicalProperties=PhysicalProperties.new(.01,0,0,0,100)
 local ballast=Instance.new("Part")
 ballast.Name=part.Name.."Mass"
 ballast.Size=Vector3.one
 ballast.CFrame=part.CFrame
 ballast.Transparency=1;ballast.CanCollide=false;ballast.CanTouch=false;ballast.CanQuery=false
 ballast.Massless=false
 ballast.CustomPhysicalProperties=PhysicalProperties.new(math.max(mass-part:GetMass(),.01),0,0,0,100)
 local w=Instance.new("WeldConstraint");w.Part0=part;w.Part1=ballast;w.Parent=ballast
 ballast.Parent=rig
 return ballast
end
local frameMass=rootMass(bike.Chassis,cfg.FrameMass)
frameMass.Size=Vector3.new(1,2,4.8)*Vector3.new(math.sqrt(cfg.InertiaScale.X),math.sqrt(cfg.InertiaScale.Y),math.sqrt(cfg.InertiaScale.Z))
frameMass.CFrame=bike.Chassis.CFrame*CFrame.new(cfg.CenterOfMass)
frameMass.CustomPhysicalProperties=PhysicalProperties.new((cfg.FrameMass-bike.Chassis:GetMass())/(frameMass.Size.X*frameMass.Size.Y*frameMass.Size.Z),0,0,0,100)
-- WeldConstraint preserves offsets, so rebind after positioning the ballast.
local frameWeld=frameMass:FindFirstChildOfClass("WeldConstraint")
frameWeld.Enabled=false;frameWeld.Enabled=true
rootMass(rig.Steering,cfg.SteeringMass)
rootMass(rig.LowerFork,cfg.ForkMass)
rootMass(rig.RearArm,cfg.SwingarmMass)
for i,wheel in {rig.Front,rig.Rear} do
 wheel.Massless=false;wheel.RootPriority=127
 wheel.CustomPhysicalProperties=PhysicalProperties.new(.01,0,0,0,100)
 local tire=rig[i==1 and "FrontWheelCollision" or "RearWheelCollision"]
 local width=i==1 and cfg.Tires.FrontWidth or cfg.Tires.RearWidth
 local mass=i==1 and cfg.FrontWheelMass or cfg.RearWheelMass
 local radius=wheel:GetAttribute("Radius")
 for _,joint in rig:GetDescendants() do
  if joint:IsA("WeldConstraint") and (joint.Part0==tire or joint.Part1==tire) then joint:Destroy() end
 end
 tire.Shape=Enum.PartType.Cylinder
 tire.Size=Vector3.new(width,2*radius,2*radius)
 tire.CFrame=wheel.CFrame
 tire.CanCollide=true;tire.CanTouch=false;tire.CanQuery=false;tire.Massless=false
 tire.CustomPhysicalProperties=PhysicalProperties.new(mass/(math.pi*radius*radius*width),cfg.Tires.Friction,0,1,100)
 local weld=Instance.new("WeldConstraint");weld.Part0=wheel;weld.Part1=tire;weld.Parent=tire
end
bike.Chassis.CanCollide=true
bike.Chassis.CustomPhysicalProperties=PhysicalProperties.new(.01,.3,0,1,100)

local function jointAttachments(p0,p1,name,position,axis,secondary)
 axis=axis.Unit
 secondary=(secondary-axis*secondary:Dot(axis)).Unit
 local cf=CFrame.fromMatrix(position,axis,secondary,axis:Cross(secondary))
 local a=Instance.new("Attachment");a.Name=name.."0";a.CFrame=p0.CFrame:ToObjectSpace(cf);a.Parent=p0
 local b=Instance.new("Attachment");b.Name=name.."1";b.CFrame=p1.CFrame:ToObjectSpace(cf);b.Parent=p1
 return a,b
end
local function hinge(p0,p1,name,position,axis,secondary)
 local a,b=jointAttachments(p0,p1,name,position,axis,secondary)
 local h=Instance.new("HingeConstraint");h.Name=name;h.Attachment0=a;h.Attachment1=b
 h.Restitution=0;h.Parent=mechanics
 return h
end
local steer=hinge(bike.Chassis,rig.Steering,"SteeringHinge",rig.Steering.Position,rig.Steering.CFrame.UpVector,bike.Chassis.CFrame.RightVector)
steer.ActuatorType=Enum.ActuatorType.Servo
steer.AngularSpeed=cfg.Steering.ServoSpeed;steer.ServoMaxTorque=cfg.Steering.ServoTorque
steer.LimitsEnabled=true;steer.LowerAngle=-35;steer.UpperAngle=35
hinge(rig.LowerFork,rig.Front,"FrontAxle",rig.Front.Position,rig.Front.CFrame.RightVector,bike.Chassis.CFrame.UpVector)
hinge(rig.RearArm,rig.Rear,"RearAxle",rig.Rear.Position,rig.Rear.CFrame.RightVector,bike.Chassis.CFrame.UpVector)
local rear=hinge(bike.Chassis,rig.RearArm,"SwingarmHinge",rig.RearArm.Position,bike.Chassis.CFrame.RightVector,bike.Chassis.CFrame.UpVector)
local armLength=rig.RearArm:GetAttribute("ArmLength")
rear.LimitsEnabled=true
rear.LowerAngle=-math.deg(math.asin(cfg.Suspension.RearTravel/armLength))
rear.UpperAngle=math.deg(math.asin(cfg.Suspension.RearExtension/armLength))

local a,b=jointAttachments(rig.Steering,rig.LowerFork,"ForkSlide",rig.LowerFork.Position,rig.Steering.CFrame.UpVector,bike.Chassis.CFrame.RightVector)
local slide=Instance.new("PrismaticConstraint")
slide.Name="FrontSlide";slide.Attachment0=a;slide.Attachment1=b
slide.LimitsEnabled=true
local rakeCos=math.abs(rig.Steering.CFrame.UpVector.Y)
slide.LowerLimit=-cfg.Suspension.FrontExtension/rakeCos
slide.UpperLimit=cfg.Suspension.FrontTravel/rakeCos
slide.Restitution=0;slide.Parent=mechanics

local function spring(p0,p1,name,top,bottom,travel,ratio,share,sag)
 local a=Instance.new("Attachment");a.Name=name.."Top";a.Position=p0.CFrame:PointToObjectSpace(top);a.Parent=p0
 local b=Instance.new("Attachment");b.Name=name.."Bottom";b.Position=p1.CFrame:PointToObjectSpace(bottom);b.Parent=p1
 local rest=(top-bottom).Magnitude
 local gravity=cfg.Gravity/cfg.MetersPerStud
 local stiffness=share*gravity/(sag*ratio*ratio)
 local s=Instance.new("SpringConstraint")
 s.Name=name;s.Attachment0=a;s.Attachment1=b
 s.Stiffness=stiffness;s.Damping=2*math.sqrt(stiffness*share/(ratio*ratio))*cfg.Suspension.CompressionDamping
 s.FreeLength=rest+share*gravity/(stiffness*ratio)
 s.MaxForce=share*gravity/ratio*cfg.Suspension.MaxLoadMultiplier
 s:SetAttribute("RestLength",rest);s:SetAttribute("Travel",travel*ratio)
 s:SetAttribute("BaseStiffness",stiffness);s:SetAttribute("MotionRatio",ratio)
 s.Parent=mechanics
 return s
end
local loaded=cfg.FrameMass+cfg.ForkMass+cfg.SteeringMass+cfg.SwingarmMass+cfg.RiderMass
spring(rig.Steering,rig.LowerFork,"FrontSpring",rig.Steering.Position,rig.LowerFork.Position,cfg.Suspension.FrontTravel,1/rakeCos,loaded*.5,cfg.Suspension.FrontSag)
local frame=bike.Frame
local top=frame.CFrame:PointToWorldSpace(frame:GetAttribute("ShockTopRaw")*(frame.Size/frame.MeshSize))
local bottom=rig.RearArm.ShockBottom.WorldPosition
local armCF=rig.RearArm.CFrame
local localBottom=armCF:PointToObjectSpace(bottom)
local localAxle=armCF:PointToObjectSpace(rig.Rear.Position)
local testCF=armCF*CFrame.Angles(.001,0,0)
local deltaLength=(top-testCF:PointToWorldSpace(localBottom)).Magnitude-(top-bottom).Magnitude
local deltaHeight=testCF:PointToWorldSpace(localAxle).Y-rig.Rear.Position.Y
local ratio=math.clamp(math.abs(deltaLength/deltaHeight),.12,1)
spring(bike.Chassis,rig.RearArm,"RearSpring",top,bottom,cfg.Suspension.RearTravel,ratio,loaded*.5,cfg.Suspension.RearSag)

local weight=Instance.new("Part");weight.Name="RiderBallast";weight.Size=Vector3.new(1.5,1.5,1.5)
weight.Transparency=1;weight.CanCollide=false;weight.CanTouch=false;weight.CanQuery=false
weight.CustomPhysicalProperties=PhysicalProperties.new(.01,0,0,0,100)
local position=bike.Chassis.CFrame:PointToObjectSpace(bike.DriverSeat.Position)+cfg.RiderOffset
weight.CFrame=bike.Chassis.CFrame*CFrame.new(position);weight.Parent=rig
local riderMotor=Instance.new("Motor6D");riderMotor.Name="RiderWeight"
riderMotor.Part0=bike.Chassis;riderMotor.Part1=weight;riderMotor.C0=CFrame.new(position);riderMotor.Parent=weight
for _,tire in {rig.FrontWheelCollision,rig.RearWheelCollision} do
 local no=Instance.new("NoCollisionConstraint");no.Part0=bike.Chassis;no.Part1=tire;no.Parent=mechanics
end
bike:SetAttribute("ConstraintBikeVersion",1)
bike:SetAttribute("YZ250_AssemblyMode","Physical hinge wheels and spring suspension")
bike:SetAttribute("Fallen",false)
game:GetService("ChangeHistoryService"):SetWaypoint("Install physical motorcycle rig")
return {backup=backup:GetFullName(),rearMotionRatio=ratio,frontSpring=mechanics.FrontSpring.Stiffness,rearSpring=mechanics.RearSpring.Stiffness}

