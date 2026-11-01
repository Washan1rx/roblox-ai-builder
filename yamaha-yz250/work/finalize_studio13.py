import json,pathlib
root=pathlib.Path.cwd();out=root/'outputs/YZ250_STUDIO_FIX_13'
manifest=json.loads((out/'MATERIAL_MANIFEST.json').read_text(encoding='utf-8'))
for n in ('USER_YZ_-1','USER_YZ_1'):
 manifest[n]={'rgb':[255,255,255],'material':'SmoothPlastic','reflectance':0,'preserve_texture':False}
(out/'MATERIAL_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
ids=json.loads((out/'ROBLOX_TEXTURE_IDS.json').read_text())['textures']
code='''-- Run in Studio Command Bar in Edit mode, after importing version 12.
local H=game:GetService('HttpService')
local m=workspace:FindFirstChild('YZ250_SUPERMOTO_CONTROLS_REPAIR_12') or workspace:FindFirstChild('YZ250_STUDIO_FIXED_13')
assert(m and m:IsA('Model'),'Expected YZ250 version 12 Model in Workspace')
local root=m:FindFirstChild('Frame',true)
assert(root and root:IsA('BasePart'),'Frame root missing')
local backups=game.ServerStorage:FindFirstChild('YZ250_Backups')
if not backups then backups=Instance.new('Folder');backups.Name='YZ250_Backups';backups.Parent=game.ServerStorage end
local backupName=m.Name..'_BeforeStudioFix13'
if not backups:FindFirstChild(backupName) then local b=m:Clone();b.Name=backupName;b.Parent=backups end
local specs=H:JSONDecode([==[SPECS]==])
local maps=H:JSONDecode([==[MAPS]==])
local parts={}
for _,p in m:GetDescendants() do if p:IsA('BasePart') then table.insert(parts,p);p.Anchored=true end end
local old=m:FindFirstChild('YZ250_StaticWelds');if old then old:Destroy() end
local folder=Instance.new('Folder');folder.Name='YZ250_StaticWelds';folder.Parent=m
local missing={}
for _,p in parts do
 local s=specs[p.Name]
 if not s then table.insert(missing,p.Name) end
 if maps[p.Name] then
  for _,c in p:GetChildren() do if c:IsA('SurfaceAppearance') then c:Destroy() end end
  p.TextureID='';p.Color=Color3.new(1,1,1);p.Material=Enum.Material.SmoothPlastic;p.Reflectance=0
  if p.Name=='Frame' then p.TextureID=maps[p.Name]
  else
   local a=Instance.new('SurfaceAppearance');a.Name='YZ250_BakedAppearance'
   a.ColorMap=maps[p.Name];a.NormalMap='rbxassetid://84468670340831';a.AlphaMode=Enum.AlphaMode.Overlay;a.Parent=p
  end
 elseif s and not s.preserve_texture then
  for _,c in p:GetChildren() do if c:IsA('SurfaceAppearance') then c:Destroy() end end
  if p:IsA('MeshPart') then p.TextureID='' end
  p.Color=Color3.fromRGB(s.rgb[1],s.rgb[2],s.rgb[3]);p.Material=Enum.Material[s.material];p.Reflectance=s.reflectance
 elseif s then p.Color=Color3.new(1,1,1) end
 p.CanCollide=false;p.CanTouch=false;p.Massless=p~=root
 if p~=root then local w=Instance.new('WeldConstraint');w.Name='Weld_'..p.Name;w.Part0=root;w.Part1=p;w.Parent=folder end
end
m.PrimaryPart=root;root.RootPriority=127
for _,p in parts do p.Anchored=p==root end
m:SetAttribute('YZ250_AssemblyMode','Static welded display - vehicle controls not installed')
m:SetAttribute('YZ250_StudioFixVersion',13)
return H:JSONEncode({parts=#parts,welds=#folder:GetChildren(),missing_material_specs=missing,static_display=true})
'''.replace('SPECS',json.dumps(manifest,separators=(',',':'))).replace('MAPS',json.dumps(ids,separators=(',',':')))
(out/'APPLY_STUDIO_FIX.luau').write_text(code,encoding='utf-8')
(out/'APPLY_COLORS.luau').write_text('-- Superseded by APPLY_STUDIO_FIX.luau; use the complete repair script.\n',encoding='utf-8')
(out/'README_RU.md').write_text('''# Исправление Roblox Studio 13

Исправление применено к модели YZ250_SUPERMOTO_CONTROLS_REPAIR_12 в открытой карте Place2.

263 детали соединены 262 сварными связями; рама закреплена. В Play детали остались одной сборкой. Это статичная модель: управление ездой и рабочая подвеска ещё не установлены, столкновения визуальных деталей отключены.

Шесть цветовых текстур запечены из материалов Blender и загружены с разрешения пользователя в аккаунт mkloher249 (871117494). Повторяющиеся SurfaceAppearance после FBX убраны. Для Frame использован TextureID, для пяти остальных сборок — по одному SurfaceAppearance. Восстановлены цвета шин, рукояток и прочих деталей; существующий рисунок Renthal сохранён.

## Сохранение и восстановление

В открытой карте нажмите Ctrl+S; если Studio предложит выбор, сохраните локальный файл через Save to File. Автоматически сохранить карту через окно Studio не удалось: недоступен помощник управления окнами. Не закрывайте Studio без сохранения.

Резервная модель до изменений находится в ServerStorage/YZ250_Backups. Скрипт APPLY_STUDIO_FIX.luau позволяет повторить исправление после импорта версии 12: откройте его как текст, скопируйте целиком в Command Bar Studio в режиме Edit и выполните. Повторное выполнение не создаёт дополнительные связи. Скрипт не добавляет управление мотоциклом.

ROBLOX_TEXTURE_IDS.json содержит идентификаторы загруженных изображений. MATERIAL_MANIFEST.json хранит цвета деталей; textures/ — исходные шесть PNG. PREVIEW.png — фактический снимок исправленной модели в Studio. VERIFIED.json — результаты проверки.

Основной Blender/FBX остаётся версией 12. Исходный .blend не изменён этим исправлением. Сложность геометрии не уменьшалась: для полноценной игры нужна отдельная оптимизация и настройка физики. Доступ к облачным изображениям в другой игре или у другого владельца необходимо проверить отдельно.
''',encoding='utf-8')
print('Prepared complete recovery script')
