task.spawn(function()
 local b=workspace.YZ250_DRIVE_14 local r={} local t=os.clock()
 while os.clock()-t<8 do
 local f=b.Physics.Front
 table.insert(r,{t=os.clock()-t,target=b:GetAttribute('WheelieDegrees'),pitch=b:GetAttribute('ActualPitchDegrees'),rate=b:GetAttribute('WheeliePitchRate'),front=b:GetAttribute('FrontCompression'),raw=f:GetAttribute('Compression'),frontY=f.Position.Y,ground=b:GetAttribute('FrontGrounded'),rearGround=b:GetAttribute('RearGrounded'),vy=b.Chassis.AssemblyLinearVelocity.Y,fy=f.Spring.Force.Y,axleError=b:GetAttribute('FrontAxleJointError'),landing=b:GetAttribute('LandingCount31'),impact=b:GetAttribute('LandingSpeed31')})
 task.wait(.025) end
 local json=game.HttpService:JSONEncode(r)
 local s=workspace:FindFirstChild('LandingTrace31') or Instance.new('StringValue',workspace);s.Name='LandingTrace31';s.Value=json
 end) return 'sampling'
