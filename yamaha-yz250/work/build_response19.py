import pathlib
out=pathlib.Path('outputs/YZ250_RESPONSE_19')
previous=pathlib.Path('outputs/YZ250_WHEELIE_CONTROL_18')
cfg=(previous/'SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace('PitchDriveAcceleration=65, PitchGravityAcceleration=32, PitchBrakeAcceleration=110,','PitchDriveAcceleration=200, PitchGravityAcceleration=42, PitchBrakeAcceleration=330,\n OffGasPitchAcceleration=110, ThrottlePitchExponent=1.25,')
cfg=cfg.replace('PitchDamping=1.8, MaxPitchRate=65,','PitchDamping=2.2, MaxPitchRate=120, MaxPitchDropRate=160,\n RoadBrakeNormal=24, RoadBrakeWheelie=14,\n RoadDragNormal=0.0011, RoadDragWheelie=0.00055,\n RoadCoastNormal=0.8, RoadCoastWheelie=0.35,')
cfg=cfg.replace('WheelieMaxSpeed=70','WheelieMaxSpeed=95')
(out/'SuspensionConfig.luau').write_text(cfg,encoding='utf-8')
base=(previous/'Controller.server.luau').read_text(encoding='utf-8')
base=base.replace("or typeof(b)~='boolean'", "or not (typeof(b)=='boolean' or (finite(b) and b>=0 and b<=1))")
base=base.replace('brake=b,wheelie=',"brake=(typeof(b)=='boolean' and (b and 1 or 0) or b),wheelie=")
base=base.replace('brake=false,time=0','brake=0,time=0')
base=base.replace(' local braking=(active and input.brake) or not rider', ' local brakeInput=not rider and 1 or (active and input.brake or 0)\n local braking=brakeInput>0.01')
base=base.replace(' local speedLimit=wheelieRequested and suspension.WheelieMaxSpeed or cfg.MaxSpeed',' local speedLimit=cfg.MaxSpeed\n local brakeDeceleration=wheelieMode and suspension.RoadBrakeWheelie or suspension.RoadBrakeNormal\n local roadDrag=wheelieMode and suspension.RoadDragWheelie or suspension.RoadDragNormal\n local roadCoast=wheelieMode and suspension.RoadCoastWheelie or suspension.RoadCoastNormal')
base=base.replace('if speed>1 then acceleration=-cfg.BrakeAcceleration*math.abs(throttle)','if speed>1 then acceleration=0')
start=base.index(' if braking then acceleration=')
end=base.index(' local sideSpeed=',start)
base=base[:start]+''' local roadBrakeAmount=math.max(brakeInput,speed>1 and math.max(-throttle,0) or 0)
 if roadBrakeAmount>0.001 then
  acceleration=-math.clamp(speed*4,-brakeDeceleration,brakeDeceleration)*roadBrakeAmount
 elseif math.abs(throttle)<0.02 then
  acceleration=-math.clamp(speed*.4,-roadCoast,roadCoast)
 end
 acceleration-=speed*math.abs(speed)*roadDrag
''' +base[end:]
base=base.replace(' local brakeAmount=(braking and 1 or math.max(-throttle,0))', ' local brakeAmount=math.max(brakeInput,math.max(-throttle,0))')
base=base.replace("  bike:SetAttribute('SpeedKmh'", "  bike:SetAttribute('ForwardSpeed',speed)\n  bike:SetAttribute('SpeedKmh'")
(out/'Controller.server.luau').write_text(base,encoding='utf-8')
client=(previous/'Input.client.luau').read_text(encoding='utf-8')
client=client.replace('local elapsed=0','local elapsed=0\nlocal gasValue=0\nlocal brakeValue=0')
client=client.replace("if seat~=lastSeat then mode=false;reset=false;lastSeat=seat end", "if seat~=lastSeat then mode=false;reset=false;gasValue=0;brakeValue=0;lastSeat=seat end")
client=client.replace(' elapsed+=dt;if elapsed<.06 then return end;elapsed=0',' elapsed+=dt;if elapsed<.04 then return end;local sampleDt=elapsed;elapsed=0')
client=client.replace(' bike.DriveInput:FireServer(t,s,brake,mode,reset);reset=false', ''' local requestedGas=math.max(t,0)
 local wantReverse=t<0 and (bike:GetAttribute('ForwardSpeed') or 0)<1 and (bike:GetAttribute('WheelieDegrees') or 0)<3 and not brake
 local requestedBrake=wantReverse and 0 or (brake and 1 or math.max(-t,0))
 local function approach(value,target,step)
  if target>value then return math.min(target,value+step) else return math.max(target,value-step) end
 end
 gasValue=approach(gasValue,requestedGas,sampleDt/(requestedGas>gasValue and .14 or .055))
 brakeValue=approach(brakeValue,requestedBrake,sampleDt/(requestedBrake>brakeValue and .12 or .055))
 -- Preserve reverse when already stopped; S acts as a proportional rear brake while moving.
 local command=gasValue
 if wantReverse then command=t end
 bike.DriveInput:FireServer(command,s,brakeValue,mode,reset);reset=false''')
(out/'Input.client.luau').write_text(client,encoding='utf-8')
dynamics=(out/'WheelieDynamics.luau').read_text(encoding='utf-8')
install='''-- Update control 18 in Studio Command Bar, Edit mode.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:GetAttribute('YZ250_WheelieControlVersion')==18,'Control 18 required')
local folder=game.ServerStorage.YZ250_Backups
if not folder:FindFirstChild('YZ250_BEFORE_RESPONSE_19') then local b=bike:Clone();b.Name='YZ250_BEFORE_RESPONSE_19';b.Parent=folder end
bike.WheelieDynamics.Source=[====[DYNAMICS]====]
bike.SuspensionConfig.Source=[====[CONFIG]====]
bike.DriveController.Source=[====[SERVER]====]
game.StarterPlayer.StarterPlayerScripts.YZ250_DriveInput.Source=[====[CLIENT]====]
bike:SetAttribute('YZ250_ResponseVersion',19)
return 'Sharper throttle/brake response 19 installed; road braking separated from pitch control'
'''
for marker,text in [('DYNAMICS',dynamics),('CONFIG',cfg),('SERVER',base),('CLIENT',client)]:
 assert ']====]' not in text
 install=install.replace(marker,text)
(out/'INSTALL_RESPONSE_19.luau').write_text(install,encoding='utf-8')
print('Response 19 installer prepared')
