task.spawn(function()
 local p=game.Players.LocalPlayer local c=p.Character local b=workspace.YZ250_DRIVE_14 local rows={} local start=os.clock()
 while os.clock()-start<8 do
 local body=b.Chassis local h=c.Humanoid local torso=c.UpperTorso
 local tx=select(1,body.CFrame:ToObjectSpace(torso.CFrame):ToOrientation())
 local wx=select(1,torso.Waist.Transform:ToOrientation())
 local hx=select(1,body.CFrame:ToObjectSpace(c.Head.CFrame):ToOrientation())
 local errors,offsets={},{}
 for _,ik in h:GetChildren() do if ik:IsA('IKControl') and ik.Name:match('^YZ250_') and ik.Target and ik.EndEffector then
 table.insert(errors,(ik.Target.WorldPosition-ik.EndEffector.Position).Magnitude);table.insert(offsets,ik.Offset.Position.Magnitude) end end
 local root=body.CFrame:PointToObjectSpace(c.HumanoidRootPart.Position)
 table.insert(rows,{t=os.clock()-start,torso=math.deg(tx),head=math.deg(hx),waist=math.deg(wx),rootY=root.Y,error=math.max(table.unpack(errors)),offset=math.max(table.unpack(offsets)),landing=b:GetAttribute('LandingDeflection31'),angle=b:GetAttribute('WheelieDegrees'),pose=b:GetAttribute('RiderWaistDegrees33')})
 task.wait(.02) end
 local s=workspace:FindFirstChild('RiderTrace33') or Instance.new('StringValue',workspace);s.Name='RiderTrace33';s.Value=game.HttpService:JSONEncode(rows)
 end) return 'sampling'
