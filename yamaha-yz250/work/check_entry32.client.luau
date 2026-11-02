task.spawn(function()
 local b=workspace.YZ250_DRIVE_14 local r={} local start=os.clock()
 while os.clock()-start<7 do
 local rear=b.Physics.Rear local body=b.Chassis
 table.insert(r,{t=os.clock()-start,y=body.Position.Y,vy=body.AssemblyLinearVelocity.Y,rearY=rear.Position.Y,pitch=b:GetAttribute('ActualPitchDegrees'),angle=b:GetAttribute('WheelieDegrees'),rear=b:GetAttribute('RearCompression'),front=b:GetAttribute('FrontCompression'),rearGround=b:GetAttribute('RearGrounded'),frontForce=b.Physics.Front.Spring.Force.Y,rearForce=rear.Spring.Force.Y})
 task.wait(.02) end
 local s=workspace:FindFirstChild('EntryTrace32') or Instance.new('StringValue',workspace);s.Name='EntryTrace32';s.Value=game.HttpService:JSONEncode(r)
 end) return 'sampling'
