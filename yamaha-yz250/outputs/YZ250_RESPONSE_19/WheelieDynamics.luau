local D={}
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local gas=math.clamp(math.max(throttle,0),0,1)
 local lift=(grounded and speed>=cfg.WheelieMinSpeed) and gas^cfg.ThrottlePitchExponent or 0
 local drive=math.rad(cfg.PitchDriveAcceleration)*lift
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))
 -- Closing the throttle drops the nose briskly, without applying the road brake.
 local recovery=math.clamp((math.rad(95)-angle)/math.rad(25),0,1)
 local engineDrop=math.rad(cfg.OffGasPitchAcceleration)*(1-gas)*recovery
 local stopping=math.rad(cfg.PitchBrakeAcceleration)*math.clamp(brake,0,1)
 rate+=(drive+gravity-engineDrop-stopping-cfg.PitchDamping*rate)*dt
 rate=math.clamp(rate,-math.rad(cfg.MaxPitchDropRate),math.rad(cfg.MaxPitchRate))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
return D
