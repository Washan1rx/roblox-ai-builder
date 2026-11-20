-- BikeEngine (ModuleScript), Workspace.YZ250_DRIVE_14.BikeEngine
local Engine = {}
Engine.__index = Engine
local TAU = 2*math.pi

local function curve(points,x)
 for i=2,#points do
  local a,b=points[i-1],points[i]
  if x<=b[1] then
   return a[2]+(b[2]-a[2])*math.clamp((x-a[1])/(b[1]-a[1]),0,1)
  end
 end
 return points[#points][2]
end

function Engine.new(config)
 local self=setmetatable({config=config},Engine)
 self:reset()
 return self
end

function Engine:reset()
 local c=self.config.Engine
 self.omega=c.IdleRPM*TAU/60
 self.gear=c.DefaultGear
 self.throttle=0
 self.clutch=0
 self.shiftRemaining=0
end

function Engine:shift(direction)
 if self.shiftRemaining>0 or (direction~=1 and direction~=-1) then return end
 local gear=math.clamp(self.gear+direction,0,#self.config.Engine.GearRatios)
 if gear~=self.gear then
  self.gear=gear
  self.shiftRemaining=self.config.Engine.ShiftTime
 end
end

function Engine:step(dt,input,wheelOmega)
 local c=self.config.Engine
 self.throttle+=(input.throttle-self.throttle)*(1-math.exp(-c.ThrottleResponse*dt))
 self.shiftRemaining=math.max(0,self.shiftRemaining-dt)
 local steps=math.max(1,math.ceil(dt*240))
 local h=dt/steps
 local delivered=0
 for _=1,steps do
  local rpm=self.omega*60/TAU
  local ratio=(c.GearRatios[self.gear] or 0)*c.PrimaryRatio*c.FinalDrive
  local automatic=math.clamp((rpm-c.IdleRPM)/(c.ClutchEngageRPM-c.IdleRPM),0,1)
  local target=(input.clutch or self.shiftRemaining>0 or ratio==0) and 0 or automatic
  self.clutch+=(target-self.clutch)*(1-math.exp(-c.ClutchResponse*h))
  local slip=self.omega-math.max(wheelOmega,0)*ratio
  local capacity=c.ClutchCapacityNm*self.clutch
  local clutchTorque=math.clamp(slip*c.ClutchCoupling,-capacity,capacity)
  local gas=rpm<c.LimiterRPM and self.throttle or 0
  local combustion=math.min(c.PeakTorqueNm*curve(c.TorqueCurve,rpm/c.MaxRPM),c.MaxPowerWatts/math.max(self.omega,1))*gas
  local governor=math.clamp((c.IdleRPM*TAU/60-self.omega)*0.20,0,c.IdleGovernorNm)
  local drag=c.DragNm+c.EngineBrakingNm*(1-self.throttle)
  self.omega=math.clamp(self.omega+(combustion+governor-drag-clutchTorque)/c.Inertia*h,0,c.MaxRPM*TAU/60)
  delivered+=clutchTorque*ratio*c.Efficiency/steps
 end
 return delivered/(self.config.MetersPerStud^2)
end

return Engine

