-- Evaluate the torso pose on every observer, for Motor6D and AnimationConstraint rigs.
-- Restore our previous contribution before the Animator evaluates: no cumulative rotation.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local applied={}
local throttlePose=setmetatable({}, {__mode="k"})
local function restore()
 for joint,base in applied do if joint.Parent then joint.Transform=base end end
 table.clear(applied)
end
Run.PreAnimation:Connect(restore)
Run.PreSimulation:Connect(function(dt)
 for _,player in Players:GetPlayers() do
  local c=player.Character
  local h=c and c:FindFirstChildOfClass('Humanoid')
  local seat=h and h.SeatPart
  local bike=seat and seat.Parent
  if bike and bike:GetAttribute('YZ250_RiderPoseVersion')==15 and h.RigType==Enum.HumanoidRigType.R15 then
   local function bend(part,name,angle)
    local parent=c:FindFirstChild(part);local joint=parent and parent:FindFirstChild(name)
    if joint and (joint:IsA('AnimationConstraint') or joint:IsA('Motor6D')) then
     local base=joint.Transform;applied[joint]=base
     joint.Transform=CFrame.Angles(math.rad(angle),0,0)*base
    end
   end
   local lift=math.clamp((bike:GetAttribute('WheelieDegrees') or 0)/75,0,1)
   local gas=math.clamp(bike:GetAttribute('ThrottleInput') or 0,0,1)
   local twist=(throttlePose[c] or 0)+(gas-(throttlePose[c] or 0))*(1-math.exp(-12*dt))
   throttlePose[c]=twist
   local braking=math.clamp(bike:GetAttribute('BrakeInput') or 0,0,1)
   local landing=math.clamp((bike:GetAttribute('LandingDeflection31') or 0)/.4,0,1)
   bend('UpperTorso','Waist',-32+10*lift+3*braking-10*landing)
   bend('Head','Neck',19-8*lift+4*landing)
   bend('RightHand','RightWrist',-22*twist)
   if player==Players.LocalPlayer then bike:SetAttribute('ThrottleWristDegrees',-22*twist) end
  end
 end
end)
Run.Heartbeat:Connect(function(dt)
 for _,player in Players:GetPlayers() do
  local c=player.Character;local h=c and c:FindFirstChildOfClass('Humanoid')
  local seat=h and h.SeatPart;local bike=seat and seat.Parent
  if bike and bike:GetAttribute('YZ250_RiderPoseVersion')==15 then
   for _,ik in h:GetChildren() do
    if ik:IsA('IKControl') and ik.Name:match('^YZ250_') and ik.Target and ik.EndEffector then
     -- Correct the small post-Animator torso/IK evaluation offset without changing the target on the bike.
     local error=ik.Target.WorldPosition-ik.EndEffector.Position
     local v=ik.Offset.Position+ik.Target.WorldCFrame:VectorToObjectSpace(error)*math.min(dt*3,0.15)
     if v.Magnitude>0.65 then v=v.Unit*0.65 end
     ik.Offset=CFrame.new(v)
    end
   end
  end
 end
end)
script.Destroying:Connect(restore)
