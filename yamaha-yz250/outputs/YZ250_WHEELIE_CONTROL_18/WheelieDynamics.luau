-- Reduced pitch-torque model. Radians and seconds; balance point is tunable.
local D={}
function D.step(angle,rate,throttle,brake,grounded,speed,dt,cfg)
 local lift=grounded and speed>=cfg.WheelieMinSpeed and math.max(throttle,0) or 0
 local torque=math.rad(cfg.PitchDriveAcceleration)*lift
 local gravity=-math.rad(cfg.PitchGravityAcceleration)*math.cos(angle+math.rad(90-cfg.BalancePointDegrees))
 local braking=math.rad(cfg.PitchBrakeAcceleration)*math.clamp(brake,0,1)
 rate+=(torque+gravity-braking-cfg.PitchDamping*rate)*dt
 rate=math.clamp(rate,-math.rad(cfg.MaxPitchRate),math.rad(cfg.MaxPitchRate))
 angle+=rate*dt
 local limit=math.rad(cfg.MaxWheelieDegrees)
 if angle<0 then angle=0;rate=math.max(0,rate) end
 if angle>limit then angle=limit;rate=math.min(0,rate) end
 return angle,rate
end
return D
