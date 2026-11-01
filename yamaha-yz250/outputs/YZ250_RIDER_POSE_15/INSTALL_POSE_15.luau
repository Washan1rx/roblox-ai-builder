-- Apply to existing drive version 14 in Studio Command Bar, Edit mode.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:FindFirstChild('DriveController'),'Install drive version 14 first')
local backup=game.ServerStorage.YZ250_Backups
if not backup:FindFirstChild('YZ250_DRIVE_BEFORE_POSE_15') then
 local b=bike:Clone();b.Name='YZ250_DRIVE_BEFORE_POSE_15';b.Parent=backup
end
local pose=bike:FindFirstChild('RiderPose')
if not pose then pose=Instance.new('Script');pose.Name='RiderPose';pose.Parent=bike end
pose.Source=[====[-- R15 rider pose, replicated IK targets. Restores the avatar on dismount.
local bike=script.Parent
local seat=bike:WaitForChild('DriverSeat')
local chassis=bike:WaitForChild('Chassis')
local active
local function cleanup()
 if not active then return end
 for _,ik in active.controls do ik:Destroy() end
 if active.weld and active.weld.Parent then active.weld.C0=active.weldC0 end
 for _,a in active.attachments do a:Destroy() end
 if active.humanoid.Parent then active.humanoid.AutoRotate=active.autoRotate end
 active=nil
 bike:SetAttribute('RiderPoseActive',false)
end
local function attachment(parent,name,worldPosition)
 local a=Instance.new('Attachment');a.Name='YZ250_Pose_'..name
 a.Position=parent.CFrame:PointToObjectSpace(worldPosition);a.Parent=parent
 table.insert(active.attachments,a);return a
end
local function pose()
 cleanup()
 local h=seat.Occupant
 if not h or not h.Parent then return end
 local c=h.Parent
 active={humanoid=h,autoRotate=h.AutoRotate,controls={},joints={},attachments={}}
 h.AutoRotate=false
 if h.RigType~=Enum.HumanoidRigType.R15 then
  -- R6 has no elbow/knee joints: keep its normal seat animation.
  bike:SetAttribute('RiderPoseRig','R6: standard seat pose')
  return
 end
 bike:SetAttribute('RiderPoseRig','R15')
 local session=active
 task.spawn(function()
  local weld=seat:WaitForChild('SeatWeld',2)
  if weld and active==session and seat.Occupant==h then
   session.weld=weld;session.weldC0=weld.C0
   weld.C0=CFrame.new(0,-0.85,-0.05)*weld.C0
  end
 end)
 local function limb(side,isLeg,sign)
  local root=c:FindFirstChild(side..(isLeg and 'UpperLeg' or 'UpperArm'))
  local tip=c:FindFirstChild(side..(isLeg and 'Foot' or 'Hand'))
  if not root or not tip then return end
  local part=bike:FindFirstChild((isLeg and 'R09_FOOTPEG_CAGE_' or 'H12_ROUND_GRIP_')..sign,true)
  if not part then return end
  local right=chassis.CFrame.RightVector
  local forward=chassis.CFrame.LookVector
  local up=chassis.CFrame.UpVector
  local sideSign=side=='Left' and -1 or 1
  local point=part.Position+up*(isLeg and (tip.Size.Y*0.5+0.04) or 0.06)
  if isLeg then point+=forward*0.12 end
  local target=attachment(part,side..(isLeg and 'Foot' or 'Hand'),point)
  target.WorldCFrame=CFrame.lookAt(point,point+forward,up)
  -- Knees forward, elbows outward. Poles move with the motorcycle.
  local polePoint
  if isLeg then polePoint=part.Position+forward*1.8+up*1.4+right*(sideSign*0.25)
  else polePoint=part.Position-forward*0.9+up*0.25+right*(sideSign*1.4) end
  local pole=attachment(chassis,side..(isLeg and 'Knee' or 'Elbow'),polePoint)
  local ik=Instance.new('IKControl');ik.Name='YZ250_'..side..(isLeg and 'Leg' or 'Arm')
  ik.ChainRoot=root;ik.EndEffector=tip;ik.Target=target;ik.Pole=pole
  ik.Type=Enum.IKControlType.Position
  ik.Priority=100;ik.Weight=1;ik.SmoothTime=0.08;ik.Enabled=true;ik.Parent=h
  table.insert(active.controls,ik)
 end
 limb('Left',false,'1');limb('Right',false,'-1')
 limb('Left',true,'1');limb('Right',true,'-1')
 bike:SetAttribute('RiderPoseActive',true)
end
seat:GetPropertyChangedSignal('Occupant'):Connect(pose)
script.Destroying:Connect(cleanup)
pose()
]====]
local scripts=game.StarterPlayer.StarterPlayerScripts
local localPose=scripts:FindFirstChild('YZ250_RiderPose')
if not localPose then localPose=Instance.new('LocalScript');localPose.Name='YZ250_RiderPose';localPose.Parent=scripts end
localPose.Source=[====[-- Evaluate the torso pose on every observer, for Motor6D and AnimationConstraint rigs.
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
   bend('UpperTorso','Waist',-45)
   bend('Head','Neck',25)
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
]====]
bike:SetAttribute('YZ250_RiderPoseVersion',15)
return 'Rider pose 15 installed; drive controls retained'
