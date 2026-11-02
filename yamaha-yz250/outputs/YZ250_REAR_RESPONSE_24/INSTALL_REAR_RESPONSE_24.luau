local b=workspace.YZ250_DRIVE_14
assert(b:GetAttribute('YZ250_WheelDynamicsVersion')==23,'Version 23 required')
local f=game.ServerStorage.YZ250_Backups
if not f:FindFirstChild('YZ250_BEFORE_REAR_RESPONSE_24') then
 local c=b:Clone();c.Name='YZ250_BEFORE_REAR_RESPONSE_24';c.Parent=f
end
b.SuspensionConfig.Source=[====[-- Tuning from the supplied recording; angles are degrees and speeds are studs/s.
return {
 FrontVisualExtension=.02, FrontVisualCompression=.65,
 FrontMotionResponse=4.5, FrontMotionSpeed=.20,
 FrontBearingDrag=.12, FrontBearingFriction=.25, FrontContactResponse=18,
 RearContactResponse=15, RearAirDrive=140, RearAirDrag=1.8, RearBrakeDrag=35,
 RearDriveSquat=.78, RearDriveLoadResponse=10,
 FrontSagRate=0.32, RearSagRate=0.42, Travel=0.80, Extension=0.35,
 BumpStart=0.50, DampingRatio=0.82, MotionResponse=14,
 BalanceEntry=52, BalanceFullStart=65, BalanceFullEnd=87, BalanceExit=102,
 BalanceDriveReduction=.50, BalanceDamping=5, BalanceRiseRate=32, BalanceDropRate=150,
 BalanceGravityReduction=.80, BalanceOffGasReduction=.65,
 WheelieLeanDegrees=24, WheelieLeanResponse=10, WheelieLeanReturn=8,
 WheelieYawCoupling=.45,
 MaxWheelieDegrees=180, BalancePointDegrees=72,
 PitchDriveAcceleration=360, PitchGravityAcceleration=42, PitchBrakeAcceleration=600,
 OffGasPitchAcceleration=140, ThrottlePitchExponent=1.25,
 PitchDamping=2.2, MaxPitchRate=180, MaxPitchDropRate=220,
 ReleasePitchAcceleration=180, ReleasePitchDeceleration=90, ReleasePitchRate=70,
 RoadBrakeNormal=32, RoadBrakeWheelie=32,
 RoadDragNormal=0.0006, RoadDragWheelie=0.00045,
 RoadCoastNormal=0.8, RoadCoastWheelie=0.35,
 AccelerationFadeRange=60, WheelieBalanceResponse=40, WheelieTorqueFactor=24,
 WheelieAngle=32, WheelieMinSpeed=10, WheelieMaxSpeed=95,
 WheelieRiseResponse=3.2, WheelieLandResponse=6.5,
 WheelieSteeringFactor=0.55, WheelieMaxYawRate=0.85,
}
]====]
b:SetAttribute('YZ250_RearResponseVersion',24);return 'Rear response 24 installed'