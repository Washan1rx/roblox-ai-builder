-- Set torso bind offsets before Animator/IK; apply only the throttle wrist after animation.
local Players=game:GetService('Players')
local Run=game:GetService('RunService')
local states={}
local wristApplied={}
local function restoreWrists()
 for joint,base in wristApplied do if joint.Parent then joint.Transform=base end end
 table.clear(wristApplied)
end
local function cleanup(state)
 for joint,data in state.joints do
  if data.attachment and data.attachment.Parent then data.attachment.CFrame=data.base
  elseif joint.Parent and joint:IsA('Motor6D') then joint.C0=data.base end
 end
 for ik,data in state.ik do if ik.Parent then ik.Offset=data.base end end
end
local function offsetJoint(state,character,partName,jointName,degrees)
 local part=character:FindFirstChild(partName);local joint=part and part:FindFirstChild(jointName)
 if not joint then return end
 local data=state.joints[joint]
 if not data then
  if joint:IsA('Motor6D') then data={base=joint.C0}
  elseif joint:IsA('AnimationConstraint') and joint.Attachment0 then data={base=joint.Attachment0.CFrame,attachment=joint.Attachment0}
  else return end
  state.joints[joint]=data
 end
 local value=data.base*CFrame.Angles(math.rad(degrees),0,0)
 if data.attachment then data.attachment.CFrame=value else joint.C0=value end
end
local function smoothPose(state,key,target,dt,omega,maxRate)
 local value=state[key]
 if value==nil then state[key]=target;state[key..'Rate']=0;return target end
 local rate=state[key..'Rate'] or 0
 local error=value-target
 local step=(rate+omega*error)*dt
 local decay=math.exp(-omega*dt)
 local wanted=target+(error+step)*decay
 local change=math.clamp(wanted-value,-maxRate*dt,maxRate*dt)
 state[key]=value+change
 state[key..'Rate']=math.clamp((rate-omega*step)*decay,-maxRate,maxRate)
 return state[key]
end
Run.PreAnimation:Connect(function(dt)
 restoreWrists()
 dt=math.clamp(dt,0,.05)
 local seen={}
 for _,player in Players:GetPlayers() do
  local c=player.Character;local h=c and c:FindFirstChildOfClass('Humanoid')
  local seat=h and h.SeatPart;local b=seat and seat.Parent
  if b and b:GetAttribute('YZ250_RiderStableVersion')==33 and h.RigType==Enum.HumanoidRigType.R15 then
   local state=states[c]
   if state and state.bike~=b then cleanup(state);states[c]=nil;state=nil end
   if not state then state={bike=b,joints={},ik={},twist=0,age=0,flatTime=0};states[c]=state end
   seen[c]=true
   local body=b:FindFirstChild('Chassis')
   local pitch=body and math.deg(math.asin(math.clamp(body:GetRenderCFrame().LookVector.Y,-1,1))) or 0
   local lift=math.clamp(pitch/75,0,1)
   local brake=math.clamp(b:GetAttribute('BrakeInput') or 0,0,1)
   local landing=math.clamp((b:GetAttribute('LandingDeflection31') or 0)/.4,0,1)
   state.age+=dt
   state.flatTime=(math.abs(pitch)<3 and landing<.01) and (state.flatTime+dt) or 0
   local waist=smoothPose(state,'waist',-32+10*lift+3*brake-10*landing,dt,12,35)
   local neck=smoothPose(state,'neck',19-8*lift+4*landing,dt,10,30)
   offsetJoint(state,c,'UpperTorso','Waist',waist)
   offsetJoint(state,c,'Head','Neck',neck)
   -- Targets stay fixed on grips/pegs. Never integrate last frame's IK error into the next target.
   for _,ik in h:GetChildren() do
    if ik:IsA('IKControl') and ik.Name:match('^YZ250_') then
     local data=state.ik[ik]
     if not data then data={base=ik.Offset,value=CFrame.new(),target=Vector3.zero,calibrated=false};state.ik[ik]=data end
     -- One bounded fit on level ground; never feed animated landing errors back into the target.
     if not data.calibrated and state.age>.65 and state.flatTime>.35 and ik.Target and ik.EndEffector then
      local error=ik.Target.WorldPosition-ik.EndEffector.Position
      local fit=ik.Target.WorldCFrame:VectorToObjectSpace(error)
      if fit.Magnitude>.18 then fit=fit.Unit*.18 end
      data.target=fit;data.calibrated=true
     end
     data.value=data.value:Lerp(CFrame.new(data.target),1-math.exp(-8*dt))
     ik.Offset=data.value
    end
   end
   local gas=math.clamp(b:GetAttribute('ThrottleInput') or 0,0,1)
   state.twist+=(gas-state.twist)*(1-math.exp(-12*dt))
   if player==Players.LocalPlayer then
    b:SetAttribute('RiderWaistDegrees33',waist);b:SetAttribute('RiderNeckDegrees33',neck)
    b:SetAttribute('ThrottleWristDegrees',-22*state.twist)
   end
  end
 end
 for c,state in states do if not seen[c] then cleanup(state);states[c]=nil end end
end)
Run.PreSimulation:Connect(function()
 for c,state in states do
  local hand=c:FindFirstChild('RightHand');local joint=hand and hand:FindFirstChild('RightWrist')
  if joint and (joint:IsA('Motor6D') or joint:IsA('AnimationConstraint')) then
   local base=joint.Transform;wristApplied[joint]=base
   joint.Transform=CFrame.Angles(math.rad(-22*state.twist),0,0)*base
  end
 end
end)
script.Destroying:Connect(function()
 restoreWrists();for _,state in states do cleanup(state) end
end)
