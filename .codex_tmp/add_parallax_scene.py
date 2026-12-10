from pathlib import Path
import re

scene_path = Path('Assets/Scenes/SampleScene.unity')
scene = scene_path.read_text(encoding='utf-8-sig')
if 'm_Name: Parallax Background' in scene:
    raise SystemExit('Parallax background already present; refusing to add it twice')

old_backgrounds = (
    'ENV_FloatingIslands_BackgroundTiles_13',
    'ENV_FloatingIslands_BackgroundTiles_7',
)
for name in old_backgrounds:
    pattern = re.compile(
        r'(--- !u!1 &\d+\nGameObject:\n(?:(?!--- !u!).)*?'
        + re.escape('  m_Name: ' + name)
        + r'\n(?:(?!--- !u!).)*?)  m_IsActive: 1',
        re.DOTALL,
    )
    scene, count = pattern.subn(r'\g<1>  m_IsActive: 0', scene)
    if count != 1:
        raise RuntimeError(f'Expected one legacy background {name}, found {count}')

renderer_match = re.search(
    r'--- !u!212 &2022659092\nSpriteRenderer:\n.*?(?=--- !u!4 &2022659093)',
    scene,
    re.DOTALL,
)
if not renderer_match:
    raise RuntimeError('SpriteRenderer template missing from SampleScene')
renderer_template = renderer_match.group(0)

root_go = 8100000000000000000
root_transform = 8100000000000000001
layers = [
    # name, image guid, world y, x follow, y follow, alpha, order, sprite size, viewport coverage
    ('Sky', 'f9f68dcdf6ef46bea3206ac6751c1d3d', 0, .94, .97, 1, -1000, (59.714, 33.607), 1),
    ('Floating Islands', 'f24b2ad904354ce09019b427bbd16825', -4.5, .72, .82, .9, -990, (54.3, 18.1), 0),
    ('Near Clouds', 'f6f89467c0ed45ddadf68a3c87c33418', -7, .45, .65, .75, -980, (54.3, 18.1), 0),
]

children = []
objects = []
for index, (name, guid, y, follow_x, follow_y, alpha, order, size, covered) in enumerate(layers):
    go = 8100000000000000010 + index * 10
    transform = go + 1
    renderer = go + 2
    behaviour = go + 3
    children.append(transform)
    objects.append(f'''--- !u!1 &{go}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: {transform}}}
  - component: {{fileID: {renderer}}}
  - component: {{fileID: {behaviour}}}
  m_Layer: 0
  m_Name: BG Parallax - {name}
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
''')
    sprite_renderer = renderer_template.replace(
        '--- !u!212 &2022659092', f'--- !u!212 &{renderer}'
    ).replace(
        'm_GameObject: {fileID: 2022659091}', f'm_GameObject: {{fileID: {go}}}'
    ).replace(
        'm_SortingOrder: 0', f'm_SortingOrder: {order}'
    ).replace(
        'm_Sprite: {fileID: -1305612029, guid: 04b107a82edac834cbe5f7d9f9387709, type: 3}',
        f'm_Sprite: {{fileID: 21300000, guid: {guid}, type: 3}}'
    ).replace(
        'm_Color: {r: 1, g: 1, b: 1, a: 1}',
        f'm_Color: {{r: 1, g: 1, b: 1, a: {alpha}}}'
    ).replace(
        'm_Size: {x: 3.135, y: 3.135}',
        f'm_Size: {{x: {size[0]}, y: {size[1]}}}'
    )
    objects.append(sprite_renderer)
    objects.append(f'''--- !u!4 &{transform}
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: -4.62, y: {y}, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: {root_transform}}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
''')
    objects.append(f'''--- !u!114 &{behaviour}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: 7404e87ce0d44f329e2880319d74a502, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
  targetCamera: {{fileID: 519420031}}
  horizontalFollow: {follow_x}
  verticalFollow: {follow_y}
  keepViewportCovered: {covered}
''')

root = f'''--- !u!1 &{root_go}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: {root_transform}}}
  m_Layer: 0
  m_Name: Parallax Background
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!4 &{root_transform}
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {root_go}}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children:
'''
root += ''.join(f'  - {{fileID: {child}}}\n' for child in children)
root += '''  m_Father: {fileID: 0}
  m_LocalEulerAnglesHint: {x: 0, y: 0, z: 0}
'''

marker = '--- !u!1660057539 &9223372036854775807\nSceneRoots:'
if scene.count(marker) != 1:
    raise RuntimeError('SceneRoots marker not found exactly once')
scene = scene.replace(marker, root + ''.join(objects) + marker)
scene += f'  - {{fileID: {root_transform}}}\n'
scene_path.write_text(scene, encoding='utf-8', newline='\n')
print('Added three parallax layers to', scene_path)
