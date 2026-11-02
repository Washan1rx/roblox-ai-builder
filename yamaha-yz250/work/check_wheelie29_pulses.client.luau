task.spawn(function()
 local player=game.Players.LocalPlayer;player.PlayerScripts.YZ250_DriveInput.Enabled=false
 local b=workspace.YZ250_DRIVE_14 local body=b.Chassis local r={} local start=os.clock() local nextInput=0
 while os.clock()-start<10 do
 local t=os.clock()-start local angle=b:GetAttribute('WheelieDegrees') or 0 local rate=b:GetAttribute('WheeliePitchRate') or 0
 local gas=t<1.8 and 1 or math.clamp(.30+(66-angle)*.045-rate*.01,0,1)
 if t>=3.5 and t<7 then gas=((t-3.5)%.875)<.22 and 1 or 0 end
 if t>=8 then gas=0 end
 if t>=nextInput then b.DriveInput:FireServer(gas,0,0,t>=1.8 and t<8,false);nextInput=t+.033 end
 local rear=b.Physics.Rear local o=rear.ContactReference.Value.WorldPosition
 local rendered=body:GetRenderCFrame()
 table.insert(r,{t=t,y=body.Position.Y,vy=body.AssemblyLinearVelocity.Y,pitch=b:GetAttribute('ActualPitchDegrees'),target=angle,rate=rate,rearY=rear.Position.Y,refY=o.Y,rearGround=b:GetAttribute('RearGrounded'),fy=rear.Spring.Force.Y,motion=b:GetAttribute('RearCompression'),gas=gas,renderError=(rendered.Position-body.Position).Magnitude,cy=workspace.CurrentCamera.CFrame.Position.Y})
 task.wait(1/60) end
 b.DriveInput:FireServer(0,0,1,false,false);player.PlayerScripts.YZ250_DriveInput.Enabled=true
 local s=Instance.new('StringValue',workspace);s.Name='PulseTrace29';s.Value=game.HttpService:JSONEncode(r)
 end) return 'pulse test started'
