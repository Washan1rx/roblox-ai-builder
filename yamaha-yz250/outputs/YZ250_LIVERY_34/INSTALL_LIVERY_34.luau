-- Apply in Edit mode. Appearance only; no physics or scripts are changed.
local m=assert(workspace:FindFirstChild('YZ250_DRIVE_14'),'Bike missing')
local backups=game.ServerStorage:FindFirstChild('YZ250_Backups')
if not backups then backups=Instance.new('Folder');backups.Name='YZ250_Backups';backups.Parent=game.ServerStorage end
if not backups:FindFirstChild('YZ250_BeforeLivery34') then
 local copy=m:Clone();copy.Name='YZ250_BeforeLivery34';copy.Parent=backups
end
local frame=assert(m:FindFirstChild('Frame',true),'Frame missing')
frame.TextureID='rbxassetid://115407853582690'
frame.Color=Color3.new(1,1,1)
for name,id in pairs({ForkLower='rbxassetid://100246629882888',ForkUpper_Fat='rbxassetid://112969780065974'}) do
 local p=assert(m:FindFirstChild(name,true),name..' missing')
 assert(p:FindFirstChildOfClass('SurfaceAppearance'),'Appearance missing').ColorMap=id
end
for _,p in m:GetDescendants() do
 if p:IsA('BasePart') then
  if p.Name:match('^USER_WHITE_SHROUD_SWEEP_') or p.Name:match('^USER_YZ_') then p.Transparency=1 end
  if p.Name=='SM06_FRONT_17IN_RIM' or p.Name=='SM06_REAR_17IN_RIM' then
   p.Color=Color3.fromRGB(18,30,190)
  end
 end
end
m:SetAttribute('YZ250_LiveryVersion',34)
return 'Livery 34 applied; backup in ServerStorage/YZ250_Backups/YZ250_BeforeLivery34'
