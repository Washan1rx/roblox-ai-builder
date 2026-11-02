-- Arcade-assisted dynamics calibrated against visible motion, not source-game code.
local D={}
local function smooth(a,b,x)
 local t=math.clamp((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
end
function D.balanceWeight(angle,cfg)
 local deg=math.deg(angle)
 return smooth(cfg.BalanceEntry,cfg.BalanceFullStart,deg)*(1-smooth(cfg.BalanceFullEnd,cfg.BalanceExit,deg))
end
-- Bounded speed assistance: never reduce natural return below 72% of low-speed authority.
function D.dropFactor(speed,cfg)
 return 1-(1-cfg.DropSpeedMinFactor)*smooth(cfg.DropSpeedStart,cfg.DropSpeedFull,math.abs(speed or 0))
end
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local gas=math.clamp(math.max(throttle,0),0,1)
 local b=math.clamp(brake,0,1)
 local weight=D.balanceWeight(angle,cfg)
 local lift=(grounded and speed>=cfg.WheelieMinSpeed) and gas^cfg.ThrottlePitchExponent or 0
 local drive=math.rad(cfg.PitchDriveAcceleration)*lift*(1-cfg.BalanceDriveReduction*weight)
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))*(1-cfg.BalanceGravityReduction*weight)
 local dropFactor=D.dropFactor(speed,cfg)
 if gravity<0 then gravity*=dropFactor end
 local recovery=math.clamp((math.rad(95)-angle)/math.rad(25),0,1)
 local engineDrop=math.rad(cfg.OffGasPitchAcceleration)*(1-gas)*recovery*(1-cfg.BalanceOffGasReduction*weight)
 engineDrop*=dropFactor
 local brakeScale=1-.38*weight*(1-smooth(.45,.95,b))
 local stopping=math.rad(cfg.PitchBrakeAcceleration)*b*brakeScale
 rate+=(drive+gravity-engineDrop-stopping-(cfg.PitchDamping+cfg.BalanceDamping*weight)*rate)*dt
 local riseLimit=cfg.MaxPitchRate*(1-weight)+cfg.BalanceRiseRate*weight
 local dropLimit=cfg.MaxPitchDropRate*(1-weight)+cfg.BalanceDropRate*weight
 -- Approach contact at a finite controlled speed, rather than slamming the target to zero.
 local touchdownLimit=math.sqrt(2*cfg.LandingPitchDeceleration*math.max(math.deg(angle)-2,0))+cfg.LandingTouchRate
 dropLimit=math.min(dropLimit,touchdownLimit)
 rate=math.clamp(rate,-math.rad(dropLimit),math.rad(riseLimit))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
function D.land(angle,rate,dt,cfg,brake,speed)
 -- Preserve angular inertia on release. Rear brake still gives a stronger recovery.
 if angle<=math.rad(.08) and rate<=0 then return 0,0 end
 local b=math.clamp(brake or 0,0,1)
 -- Brake retains its authority; speed mainly changes coasting and Shift-release descent.
 local factor=D.dropFactor(speed,cfg)
 local authority=(factor+(1-factor)*b)*(1+.8*b)
 local target=-math.min(cfg.ReleasePitchRate*authority,math.sqrt(2*cfg.ReleasePitchDeceleration*authority*math.deg(angle)))
 local nextRate=math.clamp(math.deg(rate),-cfg.ReleasePitchRate*authority,cfg.MaxPitchRate)
 nextRate+=math.clamp(target-nextRate,-cfg.ReleasePitchAcceleration*authority*dt,cfg.ReleasePitchAcceleration*dt)
 local nextAngle=math.min(math.rad(cfg.MaxWheelieDegrees),angle+math.rad(nextRate)*dt)
 if nextAngle<=0 then return 0,0 end
 return nextAngle,math.rad(nextRate)
end
return D
