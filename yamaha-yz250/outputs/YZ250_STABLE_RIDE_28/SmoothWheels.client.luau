-- Cosmetic wheel rotation stays out of server C0/physics and is continuous on every client.
local Run=game:GetService('RunService')
local states={}
Run.PreSimulation:Connect(function(dt)
 for _,b in workspace:GetChildren() do
  if b:IsA('Model') and b:GetAttribute('YZ250_StableRideVersion')==28 and b:FindFirstChild('Physics') then
   local state=states[b]
   if not state then state={angle={0,0}};states[b]=state end
   for i,name in {'Front','Rear'} do
    local w=b.Physics:FindFirstChild(name)
    local motor=w and w:FindFirstChild('WheelMotor')
    if motor then
     local omega=b:GetAttribute(name..'WheelOmega') or 0
     state.angle[i]=(state.angle[i]-omega*math.min(dt,.1))%(2*math.pi)
     motor.Transform=CFrame.Angles(state.angle[i],0,0)
    end
   end
  end
 end
 for b in states do if not b.Parent then states[b]=nil end end
end)
