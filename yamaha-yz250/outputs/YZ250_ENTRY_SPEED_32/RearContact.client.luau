-- Keep the rendered swingarm/axle in phase with the replicated frame during a wheelie.
-- Motor6D.Transform is local cosmetic correction; authoritative physics is unchanged by it.
local Run=game:GetService('RunService')
local Players=game:GetService('Players')
local states={}
local params=RaycastParams.new();params.FilterType=Enum.RaycastFilterType.Exclude;params.RespectCanCollide=true
Run.PreSimulation:Connect(function(dt)
 for _,b in workspace:GetChildren() do
  if b:IsA('Model') and b:GetAttribute('YZ250_EntrySpeedVersion')==32 and b:FindFirstChild('Physics') then
   local arm=b.Physics:FindFirstChild('RearArm');local w=b.Physics:FindFirstChild('Rear')
   local motor=arm and arm:FindFirstChild('SwingMotor')
   if motor and w and w:FindFirstChild('WheelMotor') then
    local state=states[b] or {angle=0};states[b]=state
    local wanted=0
    local degree=b:GetAttribute('WheelieDegrees') or 0
    if b:GetAttribute('RearGrounded') and degree>1 and degree<105 then
     local exclude={b};for _,p in Players:GetPlayers() do if p.Character then table.insert(exclude,p.Character) end end
     params.FilterDescendantsInstances=exclude
     local root=motor.Part0.CFrame*motor.C0
     local relative=motor.C1:Inverse()*w.WheelMotor.C0*w.WheelMotor.C1:Inverse()
     local function axle(a) return (root*CFrame.Angles(a,0,0)*relative).Position end
     local neutral=axle(0)
     local hit=workspace:Raycast(neutral+Vector3.yAxis*4,-Vector3.yAxis*8,params)
     if hit and hit.Normal.Y>.7 then
      local target=hit.Position.Y+w:GetAttribute('Radius')
      wanted=state.angle
      for _=1,3 do
       local value=axle(wanted).Y-target
       local slope=(axle(wanted+.001).Y-axle(wanted-.001).Y)/.002
       if math.abs(slope)>.25 then wanted=math.clamp(wanted-value/slope,-math.rad(6),math.rad(6)) end
      end
      b:SetAttribute('RearVisualError32',axle(state.angle).Y-target)
     end
    end
    local change=(wanted-state.angle)*(1-math.exp(-35*dt))
    state.angle+=math.clamp(change,-math.rad(100)*dt,math.rad(100)*dt)
    motor.Transform=CFrame.Angles(state.angle,0,0)
   end
  end
 end
 for b in states do if not b.Parent then states[b]=nil end end
end)
script.Destroying:Connect(function()
 for b in states do
  local physics=b:FindFirstChild('Physics');local arm=physics and physics:FindFirstChild('RearArm')
  local motor=arm and arm:FindFirstChild('SwingMotor')
  if motor then motor.Transform=CFrame.new() end
 end
end)
