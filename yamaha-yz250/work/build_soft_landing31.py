from pathlib import Path
out=Path('outputs/YZ250_SOFT_LANDING_31');out.mkdir(exist_ok=True)
cfg=Path('outputs/YZ250_STRONG_SUSPENSION_30/SuspensionConfig.luau').read_text(encoding='utf-8')
cfg=cfg.replace('return {','''return {
 LandingPitchDeceleration=120, LandingTouchRate=22,
 LandingLoadPerSpeed=.10, MaxLandingDeflection=.40, LandingLoadDecay=3.2,
 LandingNodDegrees=3.5,
 LandingBalanceResponse=14, LandingSettleTime=.9,
 LandingForkSpeed=2.8, LandingForkReturn=.65, LandingForkResponse=20,''',1)
dynamics=Path('outputs/YZ250_REFINEMENT_22/WheelieDynamics.luau').read_text(encoding='utf-8')
old='local dropLimit=cfg.MaxPitchDropRate*(1-weight)+cfg.BalanceDropRate*weight'
assert old in dynamics
dynamics=dynamics.replace(old,old+'''
 -- Approach contact at a finite controlled speed, rather than slamming the target to zero.
 local touchdownLimit=math.sqrt(2*cfg.LandingPitchDeceleration*math.max(math.deg(angle)-2,0))+cfg.LandingTouchRate
 dropLimit=math.min(dropLimit,touchdownLimit)''')
s=Path('outputs/YZ250_STRONG_SUSPENSION_30/Controller.server.luau').read_text(encoding='utf-8')
s=s.replace('local rearLoadRate=0','''local rearLoadRate=0
local frontWasGrounded=false
local landingArmed=false
local landingTimer=0
local frontImpactDeflection=0
local landingCount=0''',1)
s=s.replace('local contacts=0','''landingTimer=math.max(0,landingTimer-dt)
 frontImpactDeflection*=math.exp(-suspension.LandingLoadDecay*dt)
 if wheeliePitch>math.rad(12) then landingArmed=true end
 local contacts=0''',1)
s=s.replace('local pointVelocity=body:GetVelocityAtPosition(origin):Dot(hit.Normal)','''local pointVelocity=body:GetVelocityAtPosition(origin):Dot(hit.Normal)
   local tireClearance=(w.Position-hit.Position):Dot(hit.Normal)-(w:GetAttribute('Radius') or 0)
   if i==1 and landingArmed and tireClearance<.12 and pointVelocity<0 then
    local incoming=math.max(-pointVelocity,0)
    frontImpactDeflection=math.clamp(incoming*suspension.LandingLoadPerSpeed,0,suspension.MaxLandingDeflection)
    landingTimer=suspension.LandingSettleTime
    landingArmed=false;landingCount+=1
    bike:SetAttribute('LandingSpeed31',incoming)
    bike:SetAttribute('LandingCount31',landingCount)
   end''',1)
s=s.replace('local driveLoad=i==2 and k*suspension.RearDriveSquat*rearDriveLoad or 0','''-- Transient front load is proportional to touchdown speed and acts on the physical spring.
   local driveLoad=i==2 and k*suspension.RearDriveSquat*rearDriveLoad or k*frontImpactDeflection''',1)
s=s.replace('local acceleration=0','''frontWasGrounded=grounded[1]
 bike:SetAttribute('LandingDeflection31',frontImpactDeflection)
 local acceleration=0''',1)
old='''   local change=(compression-motion[i])*(1-math.exp(-suspension.FrontMotionResponse*dt))
   motion[i]+=math.clamp(change,-suspension.FrontMotionSpeed*dt,suspension.FrontMotionSpeed*dt)'''
assert old in s
s=s.replace(old,'''   -- Compression absorbs the hit quickly; rebound remains slower and air extension stays limited.
   local response=grounded[1] and (landingTimer>0 and suspension.LandingForkResponse or 14) or suspension.FrontMotionResponse
   local compressSpeed=grounded[1] and (landingTimer>0 and suspension.LandingForkSpeed or 1.2) or suspension.FrontMotionSpeed
   local reboundSpeed=grounded[1] and suspension.LandingForkReturn or suspension.FrontMotionSpeed
   local change=(compression-motion[i])*(1-math.exp(-response*dt))
   motion[i]+=math.clamp(change,-reboundSpeed*dt,compressSpeed*dt)''')
s=s.replace('balance.Responsiveness=fastAttitude and suspension.WheelieBalanceResponse or cfg.BalanceResponse','balance.Responsiveness=landingTimer>0 and suspension.LandingBalanceResponse or (fastAttitude and suspension.WheelieBalanceResponse or cfg.BalanceResponse)')
s=s.replace('-- Bank about the travel direction', '''local landingNod=math.clamp(math.atan(frontImpactDeflection/wheelbase),0,math.rad(suspension.LandingNodDegrees))
 pitch-=landingNod
 bike:SetAttribute('LandingNodDegrees31',math.deg(landingNod))
 -- Bank about the travel direction''',1)
s=s.replace('wheelOmega={0,0};rearDriveLoad=0;rearLoadRate=0;chainTravel=0','wheelOmega={0,0};rearDriveLoad=0;rearLoadRate=0;chainTravel=0\n  landingTimer=0;frontImpactDeflection=0;landingArmed=false;frontWasGrounded=false')
for name,content in [('Controller.server.luau',s),('SuspensionConfig.luau',cfg),('WheelieDynamics.luau',dynamics)]:
 (out/name).write_text(content,encoding='utf-8')
rider=Path('outputs/YZ250_WHEEL_DYNAMICS_23/RiderPose.client.luau').read_text(encoding='utf-8')
rider=rider.replace("bend('UpperTorso','Waist',-32+10*lift+3*braking)","local landing=math.clamp((bike:GetAttribute('LandingDeflection31') or 0)/.4,0,1)\n   bend('UpperTorso','Waist',-32+10*lift+3*braking-10*landing)")
rider=rider.replace("bend('Head','Neck',19-8*lift)","bend('Head','Neck',19-8*lift+4*landing)")
(out/'RiderPose.client.luau').write_text(rider,encoding='utf-8')
install="""local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_StrongSuspensionVersion')==30,'Version 30 required')
local backups=game.ServerStorage.YZ250_Backups
if not backups:FindFirstChild('YZ250_BEFORE_SOFT_LANDING_31') then
 local clone=b:Clone();clone.Name='YZ250_BEFORE_SOFT_LANDING_31';clone.Parent=backups
end
if not backups:FindFirstChild('YZ250_RIDER_BEFORE_LANDING_31') then
 local rider=game.StarterPlayer.StarterPlayerScripts.YZ250_RiderPose:Clone();rider.Name='YZ250_RIDER_BEFORE_LANDING_31';rider.Parent=backups
end
"""
for name,content in [('DriveController',s),('SuspensionConfig',cfg),('WheelieDynamics',dynamics)]:
 install+=f'b.{name}.Source=[====[{content}]====]\n'
install+='game.StarterPlayer.StarterPlayerScripts.YZ250_RiderPose.Source=[====['+rider+']====]\n'
install+="b:SetAttribute('YZ250_SoftLandingVersion',31);return 'Soft landing 31 installed; restart Play'"
(out/'INSTALL_SOFT_LANDING_31.luau').write_text(install,encoding='utf-8')
