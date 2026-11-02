-- Evaluate the torso pose on every observer, for Motor6D and AnimationConstraint rigs.
-- Restore our previous contribution before the Animator evaluates: no cumulative rotation.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local applied={}
local function restore()
 for joint,base in applied do if joint.Parent then joint.Transform=base end end
 table.clear(applied)
end
Run.PreAnimation:Connect(restore)
Run.PreSimulation:Connect(function()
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
   bend('UpperTorso','Waist',-45+14*lift)
   bend('Head','Neck',25-10*lift)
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
