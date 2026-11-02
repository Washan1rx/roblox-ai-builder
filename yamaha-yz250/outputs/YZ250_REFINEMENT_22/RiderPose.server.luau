-- R15 rider pose, replicated IK targets. Restores the avatar on dismount.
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
   weld.C0=CFrame.new(0,-0.75,-0.12)*weld.C0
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
  else polePoint=part.Position+forward*0.15+up*0.60+right*(sideSign*1.0) end
  local pole=attachment(chassis,side..(isLeg and 'Knee' or 'Elbow'),polePoint)
  local ik=Instance.new('IKControl');ik.Name='YZ250_'..side..(isLeg and 'Leg' or 'Arm')
  ik.ChainRoot=root;ik.EndEffector=tip;ik.Target=target;ik.Pole=pole
  ik.Type=Enum.IKControlType.Position
  ik.Priority=100;ik.Weight=1;ik.SmoothTime=isLeg and 0.08 or 0.035;ik.Enabled=true;ik.Parent=h
  table.insert(active.controls,ik)
 end
 limb('Left',false,'1');limb('Right',false,'-1')
 limb('Left',true,'1');limb('Right',true,'-1')
 bike:SetAttribute('RiderPoseActive',true)
end
seat:GetPropertyChangedSignal('Occupant'):Connect(pose)
script.Destroying:Connect(cleanup)
pose()

