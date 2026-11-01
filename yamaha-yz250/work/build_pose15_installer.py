import pathlib
out=pathlib.Path('outputs/YZ250_RIDER_POSE_15')
source=(out/'RiderPose.server.luau').read_text(encoding='utf-8')
client=(out/'RiderPose.client.luau').read_text(encoding='utf-8')
assert ']====]' not in source
code='''-- Apply to existing drive version 14 in Studio Command Bar, Edit mode.
local bike=workspace:FindFirstChild('YZ250_DRIVE_14')
assert(bike and bike:FindFirstChild('DriveController'),'Install drive version 14 first')
local backup=game.ServerStorage.YZ250_Backups
if not backup:FindFirstChild('YZ250_DRIVE_BEFORE_POSE_15') then
 local b=bike:Clone();b.Name='YZ250_DRIVE_BEFORE_POSE_15';b.Parent=backup
end
local pose=bike:FindFirstChild('RiderPose')
if not pose then pose=Instance.new('Script');pose.Name='RiderPose';pose.Parent=bike end
pose.Source=[====[SOURCE]====]
local scripts=game.StarterPlayer.StarterPlayerScripts
local localPose=scripts:FindFirstChild('YZ250_RiderPose')
if not localPose then localPose=Instance.new('LocalScript');localPose.Name='YZ250_RiderPose';localPose.Parent=scripts end
localPose.Source=[====[CLIENT]====]
bike:SetAttribute('YZ250_RiderPoseVersion',15)
return 'Rider pose 15 installed; drive controls retained'
'''.replace('SOURCE',source).replace('CLIENT',client)
(out/'INSTALL_POSE_15.luau').write_text(code,encoding='utf-8')
print('Pose installer prepared')
