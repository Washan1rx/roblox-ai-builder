-- BikeConfig (ModuleScript), Workspace.YZ250_DRIVE_14.BikeConfig
-- Masses are kilograms. Engine and brake torque are Nm.
-- Lengths are studs, with 0.28 metres per stud. Gravity is converted accordingly.
return {
 MetersPerStud = 0.28,
 Gravity = 9.81,
 FrameMass = 86,
 FrontWheelMass = 4,
 RearWheelMass = 5,
 ForkMass = 2.5,
 SwingarmMass = 2.5,
 SteeringMass = 1,
 RiderMass = 65,
 CenterOfMass = Vector3.new(0, -0.10, 0.35),
 RiderOffset = Vector3.new(0, 1.3, 0.4),
 RiderLeanTravel = 1.4,
 RiderLeanResponse = 5,
 InertiaScale = Vector3.new(1, 1, 1),

 Engine = {
  IdleRPM = 1500, MaxRPM = 11000, LimiterRPM = 10500,
  PeakTorqueNm = 52, MaxPowerWatts = 38000,
  -- Normalised RPM, normalised torque. Linear interpolation between points.
  TorqueCurve = {{0,0.3},{0.15,0.55},{0.35,0.72},{0.55,0.95},{0.70,1},{0.85,0.90},{1,0.60}},
  Inertia = 0.09,
  DragNm = 2.0, EngineBrakingNm = 10,
  IdleGovernorNm = 22,
  ThrottleResponse = 12,
  PrimaryRatio = 2.8, FinalDrive = 3.2,
  GearRatios = {2.7,2.1,1.65,1.35,1.15},
  DefaultGear = 1, ShiftTime = 0.16, Efficiency = 0.92,
  ClutchCapacityNm = 82, ClutchCoupling = 0.45,
  ClutchEngageRPM = 3000, ClutchResponse = 9,
 },
 Tires = {
  Friction = 1.35, FrictionResponse = 5,
  FrontWidth = 0.55, RearWidth = 0.70,
  RollingDragNm = 0.12, AirBearingDragNm = 0.015,
  ContactTolerance = 0.10,
  Surface = {Asphalt=1,Concrete=0.95,Pavement=0.95,Grass=0.60,Ground=0.65,Sand=0.45,Mud=0.40,Ice=0.12},
 },
 Brakes = {
  FrontNm = 135, RearNm = 95,
  FrontBias = 0.68, RearBias = 0.32,
  ViscousNm = 45,
  ParkingInput = 0.12,
 },
 Suspension = {
  FrontTravel = 0.82, FrontExtension = 0.22,
  RearTravel = 0.82, RearExtension = 0.25,
  FrontSag = 0.30, RearSag = 0.35,
  CompressionDamping = 1.05, ReboundDamping = 1.25,
  BumpStart = 0.78, BumpStiffness = 3.5,
  MaxLoadMultiplier = 7,
 },
 Steering = {
  MaxAngle = 30, MinAngle = 4.5, SpeedScale = 30,
  Response = 10, ServoSpeed = 5, ServoTorque = 6500,
  MaxLean = 38, WheelieLean = 26,
 },
 Balance = {
  -- Roll assistance only. Pitch remains free, including beyond the balance point.
  Assist = 0.75, Frequency = 5.5, DampingRatio = 1.0,
  MaxTorqueFactor = 0.55, AirDamping = 0.15,
  WheelieDifficulty = 0.6,
  FallRollDegrees = 68, FallPitchDegrees = 115, FallDelay = 0.18,
 },
 Network = {InputHz=30, InputTimeout=0.35, TelemetryHz=20, MaxInputHz=60},
 Controls = {
  RearBrake = Enum.KeyCode.B, Clutch = Enum.KeyCode.C,
  LeanBack = Enum.KeyCode.X, LeanForward = Enum.KeyCode.Z,
  Debug = Enum.KeyCode.F3, Reset = Enum.KeyCode.R,
 },
}

