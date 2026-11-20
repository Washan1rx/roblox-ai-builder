-- BikeController (Script), Workspace.YZ250_DRIVE_14.BikeController
local Players=game:GetService("Players")
local bike=script.Parent
local config=require(bike.BikeConfig)
local Physics=require(bike.BikePhysics)
local seat=bike.DriverSeat
local remote=bike.DriveInput
local input={throttle=0,steer=0,brake=0,rearBrake=0,clutch=false,lean=0,shift=0}
local lastInput=0
local lastPacket=-1
local lastSequence=-1
local lastShift=-1
local lastReset=-10
local pendingShift=0
local savedCollision={}
local character
local state

local function finite(n)
 return typeof(n)=="number" and n==n and math.abs(n)<math.huge
end

local function owner()
 local h=seat.Occupant
 return h and Players:GetPlayerFromCharacter(h.Parent)
end

local function clearRider()
 for part,collide in savedCollision do
  if part.Parent then part.CanCollide=collide end
 end
 table.clear(savedCollision)
 character=nil
end

local function updateRider()
 clearRider()
 local h=seat.Occupant
 local mass=.01
 if h and h.Parent then
  character=h.Parent
  local realMass=0
  for _,part in character:GetDescendants() do
   if part:IsA("BasePart") then
    savedCollision[part]=part.CanCollide
    part.CanCollide=false
    if not part.Massless then realMass+=part:GetMass() end
   end
  end
  mass=math.max(config.RiderMass-realMass,.01)
 end
 local weight=bike.Physics.RiderBallast
 weight.CustomPhysicalProperties=PhysicalProperties.new(mass/(weight.Size.X*weight.Size.Y*weight.Size.Z),0,0,0,100)
 input={throttle=0,steer=0,brake=0,rearBrake=0,clutch=false,lean=0,shift=0}
 lastInput=0;lastSequence=-1;pendingShift=0
 seat.Mount.Enabled=seat.Occupant==nil
 bike:SetAttribute("Rider",owner() and owner().UserId or 0)
end

state=Physics.start(bike,function()
 if seat.Occupant and os.clock()-lastInput<config.Network.InputTimeout then
  input.shift=pendingShift
  pendingShift=0
  return input
 end
 pendingShift=0
 return {throttle=0,steer=0,brake=0,rearBrake=0,clutch=false,lean=0,shift=0}
end)

remote.OnServerEvent:Connect(function(player,packet)
 if player~=owner() or typeof(packet)~="table" then return end
 for _,name in {"throttle","steer","brake","rearBrake","lean","sequence","shift"} do
  if not finite(packet[name]) then return end
 end
 if packet.sequence%1~=0 or packet.sequence<=lastSequence then return end
 if typeof(packet.clutch)~="boolean" or typeof(packet.reset)~="boolean" then return end
 if packet.shift~=-1 and packet.shift~=0 and packet.shift~=1 then return end
 local now=os.clock()
 if now-lastPacket<1/config.Network.MaxInputHz then return end
 lastPacket=now;lastSequence=packet.sequence
 input={
  throttle=math.clamp(packet.throttle,0,1),
  steer=math.clamp(packet.steer,-1,1),
  brake=math.clamp(packet.brake,0,1),
  rearBrake=math.clamp(packet.rearBrake,0,1),
  lean=math.clamp(packet.lean,-1,1),
  clutch=packet.clutch,shift=0,
 }
 if packet.shift~=0 and now-lastShift>=config.Engine.ShiftTime then
  pendingShift=packet.shift;lastShift=now
 end
 lastInput=now
 if packet.reset and now-lastReset>2 then state:reset();lastReset=now end
end)

seat:GetPropertyChangedSignal("Occupant"):Connect(updateRider)
seat.Mount.Triggered:Connect(function(player)
 local c=player.Character
 local h=c and c:FindFirstChildOfClass("Humanoid")
 local root=c and c:FindFirstChild("HumanoidRootPart")
 if not seat.Occupant and h and h.Health>0 and root and (root.Position-seat.Position).Magnitude<12 then
  if state.fallen then state:reset() end
  seat:Sit(h)
 end
end)
script.Destroying:Connect(function() state:stop();clearRider() end)
updateRider()
bike:SetAttribute("ControllerReady",true)

