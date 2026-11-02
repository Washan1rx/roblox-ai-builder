from pathlib import Path
out=Path('outputs/YZ250_ENTRY_SPEED_32');out.mkdir(exist_ok=True)
cfg=Path('outputs/YZ250_SOFT_LANDING_31/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace('return {','''return {
 RearContactOmega=22, RearContactDamping=1.10, RearDriveTravel=.43,
 DropSpeedStart=10, DropSpeedFull=85, DropSpeedMinFactor=.72,''',1)
d=Path('outputs/YZ250_SOFT_LANDING_31/WheelieDynamics.luau').read_text(encoding='utf-8')
d=d.replace('function D.step(','''-- Bounded speed assistance: never reduce natural return below 72% of low-speed authority.
function D.dropFactor(speed,cfg)
 return 1-(1-cfg.DropSpeedMinFactor)*smooth(cfg.DropSpeedStart,cfg.DropSpeedFull,math.abs(speed or 0))
end
function D.step(''',1)
d=d.replace('local recovery=math.clamp','''local dropFactor=D.dropFactor(speed,cfg)
 if gravity<0 then gravity*=dropFactor end
 local recovery=math.clamp''',1)
d=d.replace('local brakeScale=1-.38*weight','engineDrop*=dropFactor\n local brakeScale=1-.38*weight',1)
d=d.replace('function D.land(angle,rate,dt,cfg,brake)','function D.land(angle,rate,dt,cfg,brake,speed)',1)
d=d.replace('local authority=1+.8*math.clamp(brake or 0,0,1)','''local b=math.clamp(brake or 0,0,1)
 -- Brake retains its authority; speed mainly changes coasting and Shift-release descent.
 local factor=D.dropFactor(speed,cfg)
 local authority=(factor+(1-factor)*b)*(1+.8*b)''',1)
s=Path('outputs/YZ250_SOFT_LANDING_31/Controller.server.luau').read_text(encoding='utf-8')
s=s.replace('local motion={0,0}', '''local motion={0,0}
local wheelieBaseCompression=nil
local lastRearLocal=nil
local rearJointVelocity=Vector3.zero
local lastAngularVelocity=nil
local angularAcceleration=Vector3.zero''',1)
s=s.replace('local contacts=0', '''if input.wheelie and not wheelieBaseCompression then wheelieBaseCompression=motion[2] end
 if not input.wheelie and wheeliePitch<math.rad(.5) then wheelieBaseCompression=nil end
 local rearTarget=math.clamp((wheelieBaseCompression or motion[2])+suspension.RearDriveTravel*rearDriveLoad,0,suspension.RearTravel)
 local rearLocal=body.CFrame:PointToObjectSpace(wheels[2].Position)
 local jointRate=lastRearLocal and (rearLocal-lastRearLocal)/math.max(dt,.001) or Vector3.zero
 if jointRate.Magnitude>3 then jointRate=jointRate.Unit*3 end
 rearJointVelocity+=(jointRate-rearJointVelocity)*(1-math.exp(-18*dt))
 lastRearLocal=rearLocal
 local angularVelocity=body.AssemblyAngularVelocity
 local alpha=lastAngularVelocity and (angularVelocity-lastAngularVelocity)/math.max(dt,.001) or Vector3.zero
 if alpha.Magnitude>40 then alpha=alpha.Unit*40 end
 angularAcceleration+=(alpha-angularAcceleration)*(1-math.exp(-30*dt))
 lastAngularVelocity=angularVelocity
 local contacts=0''',1)
s=s.replace('local lift=math.clamp(preload+k*compression+bumpForce-damping*pointVelocity-driveLoad,0,mass*gravity*5)','''-- The ray reference is fixed to the frame; the actual axle moves along the swingarm arc.
   -- During rear-only support, use the actual tire contact, not that approximate reference.
   local lift=preload+k*compression+bumpForce-damping*pointVelocity-driveLoad
   if i==2 and rearBlend>0 then
    local omega=suspension.RearContactOmega
    local axleVelocity=(body:GetVelocityAtPosition(w.Position)+body.CFrame:VectorToWorldSpace(rearJointVelocity)):Dot(hit.Normal)
    local support=mass*gravity/hit.Normal.Y-wheels[1].Spring.Force:Dot(hit.Normal)
    local lever=w.Position-body.AssemblyCenterOfMass
    local rotationAcceleration=angularAcceleration:Cross(lever)+angularVelocity:Cross(angularVelocity:Cross(lever))
    local feedForward=-mass*rotationAcceleration:Dot(hit.Normal)
    local contactLift=support+feedForward-mass*omega*omega*tireClearance-2*mass*omega*suspension.RearContactDamping*axleVelocity
    lift=lift*(1-rearBlend)+contactLift*rearBlend
   end
   lift=math.clamp(lift,0,mass*gravity*5)''',1)
s=s.replace("w:SetAttribute('Compression',math.clamp(compression,-suspension.Extension,suspension.Travel))", "local springTravel=i==2 and (compression*(1-rearBlend)+rearTarget*rearBlend) or compression\n   w:SetAttribute('Compression',math.clamp(springTravel,-suspension.Extension,suspension.Travel))",1)
s=s.replace('landingTimer=0;frontImpactDeflection=0;landingArmed=false;frontWasGrounded=false','landingTimer=0;frontImpactDeflection=0;landingArmed=false;frontWasGrounded=false\n  wheelieBaseCompression=nil;lastRearLocal=nil;rearJointVelocity=Vector3.zero;lastAngularVelocity=nil;angularAcceleration=Vector3.zero',1)
s=s.replace('dynamics.land(wheeliePitch,pitchRate,dt,suspension,brakeAmount)','dynamics.land(wheeliePitch,pitchRate,dt,suspension,brakeAmount,speed)',1)
s=s.replace("bike:SetAttribute('WheeliePitchRate',math.deg(pitchRate))","bike:SetAttribute('WheeliePitchRate',math.deg(pitchRate))\n bike:SetAttribute('DropSpeedFactor32',dynamics.dropFactor(speed,suspension))",1)
for name,content in [('Controller.server.luau',s),('SuspensionConfig.luau',cfg),('WheelieDynamics.luau',d)]:
 (out/name).write_text(content,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_SoftLandingVersion')==31,'Version 31 required')
local backups=game.ServerStorage.YZ250_Backups
if not backups:FindFirstChild('YZ250_BEFORE_ENTRY_SPEED_32') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_ENTRY_SPEED_32';clone.Parent=backups
end
"""
for name,content in [('DriveController',s),('SuspensionConfig',cfg),('WheelieDynamics',d)]:
 install+=f'b.{name}.Source=[====[{content}]====]\n'
install+="b:SetAttribute('YZ250_EntrySpeedVersion',32);return 'Entry speed 32 installed; restart Play'"
client=(out/'RearContact.client.luau').read_text(encoding='utf-8')
install=install.replace("b:SetAttribute('YZ250_EntrySpeedVersion'", "local sp=game.StarterPlayer.StarterPlayerScripts\nlocal s=sp:FindFirstChild('YZ250_RearContact') or Instance.new('LocalScript');s.Name='YZ250_RearContact';s.Source=[====["+client+"]====];s.Parent=sp\nb:SetAttribute('YZ250_EntrySpeedVersion'",1)
chain=Path('outputs/YZ250_CHAIN_DIRECTION_27/OriginalChain.client.luau').read_text(encoding='utf-8')
chain=chain.replace('local phase=math.floor((-travel/.077*4)%4)+1', '''local step=-travel/.077*4
  if step~=step or math.abs(step)==math.huge then step=0 end
  -- Floor first: floating modulo of a tiny negative value can round up to 4.
  local phase=(math.floor(step)%4)+1''')
(out/'OriginalChain.client.luau').write_text(chain,encoding='utf-8')
chainInstall="if not backups:FindFirstChild('YZ250_CHAIN_BEFORE_ENTRY_SPEED_32') then local c=game.StarterPlayer.StarterPlayerScripts.YZ250_Chain:Clone();c.Name='YZ250_CHAIN_BEFORE_ENTRY_SPEED_32';c.Parent=backups end\n"
chainInstall+='game.StarterPlayer.StarterPlayerScripts.YZ250_Chain.Source=[====['+chain+']====]\n'
install=install.replace("b:SetAttribute('YZ250_EntrySpeedVersion'",chainInstall+"b:SetAttribute('YZ250_EntrySpeedVersion'",1)
(out/'INSTALL_ENTRY_SPEED_32.luau').write_text(install,encoding='utf-8')
