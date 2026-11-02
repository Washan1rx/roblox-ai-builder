task.spawn(function()
 local b=workspace.YZ250_DRIVE_14 local rows={} local start=os.clock()
 while os.clock()-start<9 do
 table.insert(rows,{t=os.clock()-start,angle=b:GetAttribute('WheelieDegrees'),actual=b:GetAttribute('ActualPitchDegrees'),speed=b:GetAttribute('ForwardSpeed'),mode=b:GetAttribute('WheelieMode'),factor=b:GetAttribute('DropSpeedFactor32'),axleError=b:GetAttribute('FrontAxleJointError'),rearY=b.Physics.Rear.Position.Y,rear=b:GetAttribute('RearCompression'),front=b:GetAttribute('FrontCompression')})
 task.wait(.03) end
 local s=workspace:FindFirstChild('SpeedTrace32') or Instance.new('StringValue',workspace);s.Name='SpeedTrace32';s.Value=game.HttpService:JSONEncode(rows)
 end) return 'sampling'
