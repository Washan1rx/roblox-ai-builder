-- BikePhysics (ModuleScript), Workspace.YZ250_DRIVE_14.BikePhysics
-- Engine torque acts on real hinged wheels. There is no pitch-angle controller.
local RunService=game:GetService("RunService")
local Engine=require(script.Parent.BikeEngine)
local Physics={}

local function attachment(part,name)
 local a=Instance.new("Attachment")
 a.Name=name
 a.Parent=part
 return a
end

local function torque(part,name)
 local t=Instance.new("Torque")
 t.Name=name
 t.Attachment0=attachment(part,name.."Attachment")
 t.RelativeTo=Enum.ActuatorRelativeTo.World
 t.Parent=part
 return t
end

local function force(part,name)
 local f=Instance.new("VectorForce")
 f.Name=name
 f.Attachment0=attachment(part,name.."Attachment")
 f.ApplyAtCenterOfMass=true
 f.RelativeTo=Enum.ActuatorRelativeTo.World
 f.Parent=part
 return f
end

function Physics.start(bike,getInput)
 local config=require(bike.BikeConfig)
 local rig=bike.Physics
 local body=bike.Chassis
 local seat=bike.DriverSeat
 local engine=Engine.new(config)
 local front,rear=rig.Front,rig.Rear
 local frontTire,rearTire=rig.FrontWheelCollision,rig.RearWheelCollision
 local steerHinge=rig.Mechanics.SteeringHinge
 local frontSlide=rig.Mechanics.FrontSlide
 local frontSpring,rearSpring=rig.Mechanics.FrontSpring,rig.Mechanics.RearSpring
 local frameTorque=torque(body,"FrameControlTorque")
 local frontTorque=torque(front,"FrontAxleTorque")
 local rearTorque=torque(rear,"RearAxleTorque")
 local forkReaction=torque(rig.LowerFork,"FrontBrakeReaction")
 local armReaction=torque(rig.RearArm,"RearBrakeReaction")
 local roots={body,rig.Steering,rig.LowerFork,rig.RearArm,front,rear}
 local gravityForces={}
 for _,root in roots do
  gravityForces[root]=force(root,"ScaledGravity")
  if root:CanSetNetworkOwnership() then root:SetNetworkOwner(nil) end
 end
 local params=RaycastParams.new()
 params.FilterType=Enum.RaycastFilterType.Exclude
 params.RespectCanCollide=true
 local state={engine=engine,fallen=false}
 local steer,lean=0,0
 local elapsed,fallTime=0,0
 local frontLast,rearLast=frontSpring.CurrentLength,rearSpring.CurrentLength
 local frontMu,rearMu=config.Tires.Friction,config.Tires.Friction
 local chain=0
 local lastFront=false
 local impact=0
 local initial=bike:GetPivot()
 local riderMotor=rig.RiderBallast.RiderWeight
 local riderBase=riderMotor.C0
 local function contact(wheel,tire)
  local radius=wheel:GetAttribute("Radius")
  local result=workspace:Raycast(wheel.Position+Vector3.yAxis*0.20,-Vector3.yAxis*(radius+0.45),params)
  if not result then return false,nil,math.huge end
  local alignment=math.abs(tire.CFrame.RightVector:Dot(result.Normal))
  local support=radius*math.sqrt(math.max(0,1-alignment*alignment))+tire.Size.X*.5*alignment
  local gap=(wheel.Position-result.Position):Dot(result.Normal)-support
  return gap<config.Tires.ContactTolerance,result,gap
 end
 local function suspension(spring,lastLength,dt,massShare)
  local rest=spring:GetAttribute("RestLength")
  local travel=spring:GetAttribute("Travel")
  local compression=math.max(rest-spring.CurrentLength,0)
  local fraction=compression/math.max(travel,.01)
  local bump=math.clamp((fraction-config.Suspension.BumpStart)/(1-config.Suspension.BumpStart),0,1)
  local stiffness=spring:GetAttribute("BaseStiffness")*(1+config.Suspension.BumpStiffness*bump*bump)
  local compressing=spring.CurrentLength<lastLength
  local ratio=compressing and config.Suspension.CompressionDamping or config.Suspension.ReboundDamping
  spring.Stiffness=stiffness
  spring.Damping=2*math.sqrt(stiffness*massShare)*ratio
  return spring.CurrentLength,compression
 end

 function state:reset()
  engine:reset()
  self.fallen=false
  fallTime=0
  steer,lean=0,0
  bike:PivotTo(initial+Vector3.yAxis*.20)
  for _,root in roots do
   root.AssemblyLinearVelocity=Vector3.zero
   root.AssemblyAngularVelocity=Vector3.zero
  end
  bike:SetAttribute("Fallen",false)
 end

 local connection=RunService.PreSimulation:Connect(function(dt)
  if not body.Parent then return end
  dt=math.min(dt,.05)
  local input=getInput()
  local occupant=seat.Occupant
  params.FilterDescendantsInstances=occupant and {bike,occupant.Parent} or {bike}
  if input.shift~=0 then engine:shift(input.shift);input.shift=0 end
  local metres=config.MetersPerStud
  local g=config.Gravity/metres
  local totalMass=0
  for _,root in roots do
   local mass=root.AssemblyMass
   totalMass+=mass
   gravityForces[root].Force=Vector3.yAxis*mass*(workspace.Gravity-g)
  end
  local frontGrounded,frontHit=contact(front,frontTire)
  local rearGrounded,rearHit=contact(rear,rearTire)
  local right=body.CFrame.RightVector
  local horizontalRight=Vector3.new(right.X,0,right.Z)
  if horizontalRight.Magnitude<.1 then horizontalRight=Vector3.xAxis end
  horizontalRight=horizontalRight.Unit
  local forward=Vector3.yAxis:Cross(horizontalRight).Unit
  local velocity=body.AssemblyLinearVelocity
  local speed=velocity:Dot(forward)
  local frontOmega=-(front.AssemblyAngularVelocity-rig.LowerFork.AssemblyAngularVelocity):Dot(front.CFrame.RightVector)
  local rearOmega=-(rear.AssemblyAngularVelocity-rig.RearArm.AssemblyAngularVelocity):Dot(rear.CFrame.RightVector)
  local pitch=math.atan2(body.CFrame.LookVector.Y,body.CFrame.UpVector.Y)
  local roll=math.atan2(right.Y,math.max(horizontalRight:Dot(right),.001))
  local pitchRate=body.AssemblyAngularVelocity:Dot(right)
  local targetLean=input.lean
  lean+=(targetLean-lean)*(1-math.exp(-config.RiderLeanResponse*dt))
  riderMotor.C0=riderBase*CFrame.new(0,.12*math.abs(lean),config.RiderLeanTravel*lean)

  local engineInput={throttle=input.throttle,clutch=input.clutch}
  if state.fallen or not occupant then engineInput.throttle=0;engineInput.clutch=true end
  local drive=engine:step(dt,engineInput,rearOmega)
  local frontBrake=input.brake*config.Brakes.FrontBias
  local rearBrake=math.max(input.rearBrake,input.brake*config.Brakes.RearBias)
  if math.abs(speed)<.5 and input.throttle<.01 then
   rearBrake=math.max(rearBrake,config.Brakes.ParkingInput)
   frontBrake=math.max(frontBrake,config.Brakes.ParkingInput)
  end
  local frontBrakeNm=-math.clamp(frontOmega*config.Brakes.ViscousNm,-config.Brakes.FrontNm*frontBrake,config.Brakes.FrontNm*frontBrake)
  local rearBrakeNm=-math.clamp(rearOmega*config.Brakes.ViscousNm,-config.Brakes.RearNm*rearBrake,config.Brakes.RearNm*rearBrake)
  local frontDrag=frontGrounded and config.Tires.RollingDragNm or config.Tires.AirBearingDragNm
  local rearDrag=rearGrounded and config.Tires.RollingDragNm or config.Tires.AirBearingDragNm
  local frontBrakeTorque=(frontBrakeNm-frontOmega*frontDrag)/(metres*metres)
  local rearBrakeTorque=(rearBrakeNm-rearOmega*rearDrag)/(metres*metres)
  local frontAxis=front.CFrame.RightVector
  local rearAxis=rear.CFrame.RightVector
  frontTorque.Torque=-frontAxis*frontBrakeTorque
  rearTorque.Torque=-rearAxis*(drive+rearBrakeTorque)
  forkReaction.Torque=frontAxis*frontBrakeTorque
  armReaction.Torque=rearAxis*rearBrakeTorque

  steer+=(input.steer-steer)*(1-math.exp(-config.Steering.Response*dt))
  local maxAngle=math.max(config.Steering.MinAngle,config.Steering.MaxAngle/(1+math.abs(speed)/config.Steering.SpeedScale))
  steerHinge.TargetAngle=-steer*maxAngle
  local contactWeight=(frontGrounded or rearGrounded) and 1 or 0
  local wheelie=math.clamp((math.deg(pitch)-8)/45,0,1)
  local turnLean=math.atan(speed*speed*math.tan(math.rad(maxAngle))/(g*bike:GetAttribute("Wheelbase")))
  local roadLean=math.min(turnLean,math.rad(config.Steering.MaxLean))
  local rearLean=math.rad(config.Steering.WheelieLean)*math.clamp(math.abs(speed)/18,0,1)
  local targetRoll=-steer*(roadLean*(1-wheelie)+rearLean*wheelie)
  local rollAxis=-forward
  local rollRate=body.AssemblyAngularVelocity:Dot(rollAxis)
  local inertia=totalMass*4*config.InertiaScale.Z
  local omega=config.Balance.Frequency
  local assist=config.Balance.Assist*(1-.25*config.Balance.WheelieDifficulty)
  local rollTorque=inertia*(omega*omega*(targetRoll-roll)-2*config.Balance.DampingRatio*omega*rollRate)*assist
  local maxTorque=totalMass*g*3*config.Balance.MaxTorqueFactor
  rollTorque=math.clamp(rollTorque,-maxTorque,maxTorque)*contactWeight
  if state.fallen then rollTorque=0 end
  -- Engine reaction is a physical drivetrain torque, not a commanded pitch angle.
  frameTorque.Torque=rearAxis*drive+rollAxis*rollTorque
  if contactWeight==0 then
   frameTorque.Torque-=body.AssemblyAngularVelocity*config.Balance.AirDamping
  end

  local frontCompression,rearCompression
  frontLast,frontCompression=suspension(frontSpring,frontLast,dt,totalMass*.5)
  rearLast,rearCompression=suspension(rearSpring,rearLast,dt,totalMass*.5)
  if frontGrounded and not lastFront then
   impact=math.clamp(math.max(-front:GetVelocityAtPosition(front.Position-Vector3.yAxis*front:GetAttribute("Radius")).Y,0)*.02,0,.4)
  end
  lastFront=frontGrounded
  impact*=math.exp(-4*dt)
  local fallen=(math.abs(math.deg(roll))>config.Balance.FallRollDegrees or math.abs(math.deg(pitch))>config.Balance.FallPitchDegrees)
  fallTime=fallen and (fallTime+dt) or 0
  if fallTime>config.Balance.FallDelay and not state.fallen then
   state.fallen=true
   bike:SetAttribute("Fallen",true)
   if occupant then occupant.Sit=false end
  end

  elapsed+=dt
  chain-=rearOmega*.54*dt
  if elapsed>=1/config.Network.TelemetryHz then
   local telemetryDt=elapsed
   elapsed=0
   local frontSurface=frontHit and (config.Tires.Surface[frontHit.Material.Name] or 1) or 1
   local rearSurface=rearHit and (config.Tires.Surface[rearHit.Material.Name] or 1) or 1
   frontMu+=(config.Tires.Friction*frontSurface-frontMu)*(1-math.exp(-config.Tires.FrictionResponse*telemetryDt))
   rearMu+=(config.Tires.Friction*rearSurface-rearMu)*(1-math.exp(-config.Tires.FrictionResponse*telemetryDt))
   local fp=frontTire.CurrentPhysicalProperties
   local rp=rearTire.CurrentPhysicalProperties
   frontTire.CustomPhysicalProperties=PhysicalProperties.new(fp.Density,frontMu,0,1,100)
   rearTire.CustomPhysicalProperties=PhysicalProperties.new(rp.Density,rearMu,0,1,100)
   local com=body.AssemblyCenterOfMass-rear.Position
   local balancePoint=math.deg(pitch+math.atan2(com:Dot(forward),math.max(com.Y,.001)))
   local slip=(rearOmega*rear:GetAttribute("Radius")-speed)/math.max(math.abs(speed),3)
   local values={
    SpeedMph=math.floor(math.abs(speed)*metres*2.236936+.5),
    SpeedKmh=math.floor(math.abs(speed)*metres*3.6+.5),ForwardSpeed=speed,
    RPM=engine.omega*60/(2*math.pi),Gear=engine.gear,
    ThrottleInput=engine.throttle,BrakeInput=input.brake,RearBrakeInput=rearBrake,
    ClutchEngagement=engine.clutch,FrontGrounded=frontGrounded,RearGrounded=rearGrounded,
    GroundContacts=(frontGrounded and 1 or 0)+(rearGrounded and 1 or 0),
    WheelieDegrees=math.deg(pitch),ActualPitchDegrees=math.deg(pitch),
    WheeliePitchRate=math.deg(pitchRate),WheelieLeanDegrees=math.deg(roll),
    BalancePoint=balancePoint,RearWheelSlip=slip,FrontCompression=frontCompression,RearCompression=rearCompression,
    FrontWheelOmega=frontOmega,RearWheelOmega=rearOmega,ChainTravel=chain,RiderLean=lean,
    LandingDeflection31=impact,LoadedMass=totalMass,
   }
   for name,value in values do bike:SetAttribute(name,value) end
  end
 end)
 function state:stop()
  connection:Disconnect()
  for _,actuator in {frameTorque,frontTorque,rearTorque,forkReaction,armReaction} do
   local a=actuator.Attachment0
   actuator:Destroy()
   if a then a:Destroy() end
  end
  for _,f in gravityForces do local a=f.Attachment0;f:Destroy();a:Destroy() end
 end
 return state
end

return Physics

