from pathlib import Path
out=Path('outputs/YZ250_WHEELIE_SMOOTH_29');out.mkdir(exist_ok=True)
s=Path('outputs/YZ250_STABLE_RIDE_28/Controller.server.luau').read_text(encoding='utf-8')
s=s.replace('local rearDriveLoad=0','local rearDriveLoad=0\nlocal rearLoadRate=0',1)
old='rearDriveLoad+=(desiredLoad-rearDriveLoad)*(1-math.exp(-suspension.RearDriveLoadResponse*dt))'
assert old in s
s=s.replace(old,"""-- Critically damp the spring load, separately from sharp throttle/pitch controls.
 local loadOmega=6
 local loadError=rearDriveLoad-desiredLoad
 local loadStep=(rearLoadRate+loadOmega*loadError)*dt
 local decay=math.exp(-loadOmega*dt)
 rearDriveLoad=math.clamp(desiredLoad+(loadError+loadStep)*decay,0,1)
 rearLoadRate=(rearLoadRate-loadOmega*loadStep)*decay
 local supportBlend=math.clamp(math.deg(wheeliePitch)/3,0,1)
 supportBlend=supportBlend*supportBlend*(3-2*supportBlend)""")
s=s.replace('local damping=2*math.sqrt(k*mass/2)*dampingRatio','local supportMass=i==2 and mass*(.5+.5*supportBlend) or mass/2\n   if i==2 and supportBlend>0 then dampingRatio=1.15 end\n   local damping=2*math.sqrt(k*supportMass)*dampingRatio')
s=s.replace("local rearBlend=i==2 and math.clamp((math.deg(wheeliePitch)-3)/15,0,1) or 0","local rearBlend=i==2 and supportBlend or 0")
s=s.replace('force=hit.Normal*lift','force=hit.Normal*lift*(i==1 and (1-supportBlend) or 1)')
s=s.replace('wheelOmega={0,0};rearDriveLoad=0;chainTravel=0','wheelOmega={0,0};rearDriveLoad=0;rearLoadRate=0;chainTravel=0')
(out/'Controller.server.luau').write_text(s,encoding='utf-8')
camera=Path('outputs/YZ250_STABLE_RIDE_28/StableCamera.client.luau').read_text(encoding='utf-8-sig')
# Camera controller lifecycle changes still happen on Heartbeat, before rendering.
camera=camera.replace("local groundY,position","local groundY,position\nlocal activeBody")
camera=camera.replace('target:Destroy();target=nil;bike=nil','target:Destroy();target=nil;bike=nil;activeBody=nil')
camera=camera.replace('target.CFrame=CFrame.new(position)','activeBody=body')
camera=camera.replace("script.Destroying:Connect(function() connection:Disconnect();release() end)","""Run:BindToRenderStep('YZ250_CameraFollow29',Enum.RenderPriority.Camera.Value-1,function()
 if target and activeBody and activeBody.Parent then
  local rendered=activeBody:GetRenderCFrame().Position
  target.CFrame=CFrame.new(rendered.X,position.Y,rendered.Z)
 end
end)
script.Destroying:Connect(function()
 connection:Disconnect();Run:UnbindFromRenderStep('YZ250_CameraFollow29');release()
end)""")
(out/'StableCamera.client.luau').write_text(camera,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_StableRideVersion')==28,'Version 28 required')
local sp=game.StarterPlayer.StarterPlayerScripts
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_WHEELIE_SMOOTH_29') then
 local c=b:Clone();c.Name='YZ250_BEFORE_WHEELIE_SMOOTH_29';c.Parent=f
 local p=sp.YZ250_StableCamera:Clone();p.Name='YZ250_CAMERA_BEFORE_SMOOTH_29';p.Parent=f
end
"""
install+='b.DriveController.Source=[====['+s+']====]\n'
install+='sp.YZ250_StableCamera.Source=[====['+camera+']====]\n'
install+="b:SetAttribute('YZ250_WheelieSmoothVersion',29);return 'Wheelie smooth 29 installed'"
(out/'INSTALL_WHEELIE_SMOOTH_29.luau').write_text(install,encoding='utf-8')
