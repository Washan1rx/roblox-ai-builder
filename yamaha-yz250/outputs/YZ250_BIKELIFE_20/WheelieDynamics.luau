-- Video-inspired balance envelope; not extracted Project Bikelife source code.
local D={}
local function smooth(a,b,x)
 local t=math.clamp((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
end
function D.balanceWeight(angle,cfg)
 local deg=math.deg(angle)
 return smooth(cfg.BalanceEntry,cfg.BalanceFullStart,deg)*(1-smooth(cfg.BalanceFullEnd,cfg.BalanceExit,deg))
end
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local gas=math.clamp(math.max(throttle,0),0,1)
 local b=math.clamp(brake,0,1)
 local weight=D.balanceWeight(angle,cfg)
 local lift=(grounded and speed>=cfg.WheelieMinSpeed) and gas^cfg.ThrottlePitchExponent or 0
 local drive=math.rad(cfg.PitchDriveAcceleration)*lift*(1-cfg.BalanceDriveReduction*weight)
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))*(1-.92*weight)
 local recovery=math.clamp((math.rad(95)-angle)/math.rad(25),0,1)
 local engineDrop=math.rad(cfg.OffGasPitchAcceleration)*(1-gas)*recovery*(1-.98*weight)
 -- Feathering corrects the balance; a firm brake keeps full authority to lower the front.
 local brakeScale=1-.38*weight*(1-smooth(.45,.95,b))
 local stopping=math.rad(cfg.PitchBrakeAcceleration)*b*brakeScale
 local damping=cfg.PitchDamping+cfg.BalanceDamping*weight
 rate+=(drive+gravity-engineDrop-stopping-damping*rate)*dt
 local riseLimit=cfg.MaxPitchRate*(1-weight)+cfg.BalanceRiseRate*weight
 local dropLimit=cfg.MaxPitchDropRate*(1-weight)+cfg.BalanceDropRate*weight
 rate=math.clamp(rate,-math.rad(dropLimit),math.rad(riseLimit))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
return D
