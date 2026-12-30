# API reference

69 commands. Each request has the same form (see [Protocol](Protocol.md)); only `command` and `args` change.

In the tables, **required** arguments come first. When an argument is optional, its default value is given if it has one.

| Family | Commands |
|---|---|
| [Read a material](#read-a-material) | [`get_material`](#get_material), [`get_material_settings`](#get_material_settings), [`list_parameters`](#list_parameters), [`list_materials`](#list_materials), [`list_expression_types`](#list_expression_types), [`get_referenced_assets`](#get_referenced_assets), [`find_materials_using_texture`](#find_materials_using_texture), [`get_shader_maps`](#get_shader_maps), [`get_hlsl_source`](#get_hlsl_source) |
| [Create, save, delete](#create-save-delete) | [`create`](#create), [`import`](#import), [`export`](#export), [`duplicate_material`](#duplicate_material), [`clone_material`](#clone_material), [`compile_material`](#compile_material), [`save_material`](#save_material), [`save_all_dirty`](#save_all_dirty), [`delete_material`](#delete_material) |
| [Edit a graph](#edit-a-graph) | [`add_expression`](#add_expression), [`remove_expression`](#remove_expression), [`set_expression_property`](#set_expression_property), [`set_custom_node`](#set_custom_node), [`set_parameter_default`](#set_parameter_default), [`connect_pins`](#connect_pins), [`disconnect_pins`](#disconnect_pins), [`set_output`](#set_output), [`graft_output`](#graft_output) |
| [Build a whole graph](#build-a-whole-graph) | [`build_graph`](#build_graph), [`batch`](#batch) |
| [Tidy and check](#tidy-and-check) | [`layout_graph`](#layout_graph), [`wrap_in_comment`](#wrap_in_comment), [`add_named_reroute`](#add_named_reroute), [`audit_material`](#audit_material), [`audit_fix`](#audit_fix), [`diff_material`](#diff_material), [`rewrite_for_nanite`](#rewrite_for_nanite), [`render_thumbnail`](#render_thumbnail) |
| [Settings and usages](#settings-and-usages) | [`set_material_settings`](#set_material_settings), [`set_usage_flag`](#set_usage_flag), [`batch_set_usage_flag`](#batch_set_usage_flag) |
| [Material instances](#material-instances) | [`create_material_instance`](#create_material_instance), [`get_material_instance`](#get_material_instance), [`get_child_instances`](#get_child_instances), [`find_instances_by_parent`](#find_instances_by_parent), [`set_mi_scalar`](#set_mi_scalar), [`set_mi_vector`](#set_mi_vector), [`set_mi_texture`](#set_mi_texture), [`set_mi_static_switch`](#set_mi_static_switch), [`set_mi_base_property`](#set_mi_base_property), [`set_mi_parent`](#set_mi_parent), [`clear_mi_override`](#clear_mi_override), [`save_material_instance`](#save_material_instance) |
| [Material functions](#material-functions) | [`list_functions`](#list_functions), [`get_function`](#get_function), [`add_function_expression`](#add_function_expression), [`remove_function_expression`](#remove_function_expression), [`connect_function_pins`](#connect_function_pins), [`layout_function_graph`](#layout_function_graph), [`save_function`](#save_function) |
| [Parameter collections](#parameter-collections) | [`get_mpc`](#get_mpc), [`set_mpc_scalar`](#set_mpc_scalar), [`set_mpc_vector`](#set_mpc_vector) |
| [Copy part of a graph](#copy-part-of-a-graph) | [`copy_subgraph`](#copy_subgraph), [`paste_subgraph`](#paste_subgraph) |
| [Substrate](#substrate) | [`is_substrate_enabled`](#is_substrate_enabled), [`list_substrate_nodes`](#list_substrate_nodes), [`set_substrate_output`](#set_substrate_output), [`get_substrate_output`](#get_substrate_output) |
| [Plugin](#plugin) | [`get_version`](#get_version) |

## Good to know

- Requests are picked up at once by a folder watcher, with a check every 0.1 second as a safety net.
- Names can be written `from_expression` or `fromExpression`: both are accepted for the arguments listed with an underscore in this page. Arguments can be placed in `args` or next to `command`.
- Add `"dry_run": true` to a request to check its form: the answer says what would be executed, and nothing is changed.
- Most commands put their result in `data`; a few read commands put it next to `status`. Each command says which.
- **Material outputs**: `BaseColor`, `Metallic`, `Specular`, `Roughness`, `Anisotropy`, `EmissiveColor`, `Opacity`, `OpacityMask`, `Normal`, `Tangent`, `WorldPositionOffset`, `Displacement`, `SubsurfaceColor`, `ClearCoat`, `ClearCoatRoughness`, `AmbientOcclusion`, `Refraction`, `CustomizedUV0` to `CustomizedUV7`, `PixelDepthOffset`, `ShadingModel`, `SurfaceThickness`, `FrontMaterial`, `MaterialAttributes`.
- When a material uses **Use Material Attributes**, Unreal reads only the `MaterialAttributes` output and ignores the others. The plugin answers with a `warning` when you connect an ignored output.
- `batch` stops at the first error, but does not undo the operations already done.
- `get_hlsl_source` returns the settings of the material, not its HLSL, and `render_thumbnail` does not draw an image yet: Unreal does not expose them to plugins.
- Substrate is still in beta in Unreal 5.7.
- Each command writes a line in `Saved/Logs/MaterialBridge.jsonl`.

## Read a material

### `get_material`

Whole graph and settings: nodes, connections, outputs, parameters.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `output_path` | string |  | Also write the graph to this file |

```json
{"id": "1", "command": "get_material", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, next to `status`: `outputPath`. Inside them: `name`, `materialName`, `path`, `domain`, `blendMode`, `shadingModel`, `twoSided`, `useMaterialAttributes`, `parameters`, `expressions`, `nodes`, `outputs`, `functions`, `truncated`.

### `get_material_settings`

Settings, usages, and number of shader instructions and samplers.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_material_settings", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `usages`, `MaterialDomain`, `BlendMode`, `pixelShaderInstructions`, `vertexShaderInstructions`, `samplers`.

### `list_parameters`

Scalar, vector and texture parameters of a material or an instance.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "list_parameters", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `parameters`, `count`. Inside them: `name`, `type`, `value`.

### `list_materials`

Lists the materials of a folder.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `filter` | string | `/Game` | Content folder to search |

```json
{"id": "1", "command": "list_materials", "args": {}}
```

Answer, in `data`: `paths`.

### `list_expression_types`

Every node type that Unreal knows.

No arguments.

```json
{"id": "1", "command": "list_expression_types", "args": {}}
```

Answer, in `data`: `types`.

### `get_referenced_assets`

Textures, functions and collections used by a material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_referenced_assets", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `textures`, `functions`, `collections`.

### `find_materials_using_texture`

Materials that use a texture.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `texturePath` | string | **required** | Texture asset |

```json
{"id": "1", "command": "find_materials_using_texture", "args": {"texturePath": "/Game/Textures/T_Stone"}}
```

Answer, in `data`: `materials`.

### `get_shader_maps`

Compiled shader variants.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_shader_maps", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, next to `status`: `materialPath`, `shaderMaps`, `count`. Inside them: `qualityLevel`, `featureLevel`, `shaderPlatform`, `compiled`, `friendlyName`.

### `get_hlsl_source`

Domain, blend mode, shading model and sidedness of the material. See the notes.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_hlsl_source", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, next to `status`: `materialPath`, `hlsl`, `hlslLength`, `note`.

## Create, save, delete

### `create`

Creates a material, with its graph if you give one, compiles and saves it. An existing material is replaced.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Asset to create |
| `nodes` | array | **required** | `[{"id": 0, "type": "Constant", "posX": -300, "posY": 0, "properties": {}}]`. An empty list creates an empty material |
| `connections` | array |  | `[{"fromNode": 0, "fromOutput": 0, "toNode": 1, "toInput": "A"}]` |
| `materialOutputs` | array |  | `[{"fromNode": 1, "fromOutput": 0, "target": "BaseColor"}]` |
| `properties` | object |  | `MaterialDomain`, `BlendMode`, `ShadingModel` (numbers), `TwoSided` |
| `replace` | boolean | `true` | `false` refuses to replace an existing material |

```json
{"id": "1", "command": "create", "args": {"path": "/Game/Materials/M_Stone", "nodes": []}}
```

Answer: `status` and `message` only.

### `import`

Rebuilds an existing material from the same JSON as `create`, for example the answer of `export`.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `nodes` | array | **required** | As in `create` |
| `connections` | array |  | As in `create` |
| `materialOutputs` | array |  | As in `create` |
| `properties` | object |  | As in `create` |
| `replace` | boolean | `true` | `false` adds the nodes to the current graph |

```json
{"id": "1", "command": "import", "args": {"path": "/Game/Materials/M_Stone", "nodes": []}}
```

Answer: `status` and `message` only.

### `export`

Returns the graph of a material as JSON, in the format read by `import`. It is also kept in `Saved/MaterialBridge/material_export.json`.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `output_path` | string |  | Also write the graph to this file, in the format of `get_material` |

```json
{"id": "1", "command": "export", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, next to `status`: `materialName`, `materialPath`, `properties`, `nodes`, `connections`, `materialOutputs`, `outputPath`, `outputWritten`. Inside them: `id`, `type`, `name`, `posX`, `posY`, `outputs`, `fromNode`, `fromOutput`, `toNode`, `toInput`, `target`, `MaterialDomain`, `BlendMode`, `ShadingModel`, `TwoSided`, `DitheredLODTransition`, `CastContactShadow`, `OpacityMaskClipValue`, `bUsedWithSkeletalMesh`, `bUsedWithParticleSprites`, `bUsedWithBeamTrails`, `bUsedWithMeshParticles`, `bUsedWithNiagaraSprites`, `bUsedWithNiagaraRibbons`, `bUsedWithNiagaraMeshParticles`, `bUsedWithGeometryCache`, `bUsedWithStaticLighting`, `bUsedWithMorphTargets`, `bUsedWithSplineMeshes`, `bUsedWithInstancedStaticMeshes`, `bUsedWithGeometryCollections`, `bUsedWithClothing`, `bUsedWithWater`, `bUsedWithHairStrands`, `bUsedWithLidarPointCloud`, `bUsedWithVirtualHeightfieldMesh`, `bUsedWithNanite`, `bUsedWithVolumetricCloud`, `bUsedWithHeterogeneousVolumes`, `usageFlags`, `path`, `domain`, `blendMode`, `shadingModel`, `twoSided`, `useMaterialAttributes`, `parameters`, `expressions`, `functions`, `truncated`, `R`, `G`, `B`, `A`, `Constant`, `ParameterName`, `DefaultValue`, `SamplerType`, `Texture`, `SceneTextureId`, `ConstA`, `ConstB`, `ConstAlpha`, `EqualsThreshold`, `MinDefault`, `MaxDefault`, `SpeedX`, `SpeedY`, `Scale`, `Levels`, `DataIndex`, `ConstDefaultValue`, `CoordinateIndex`, `UTiling`, `VTiling`, `TransformSourceType`, `TransformType`, `ConstExponent`, `Code`, `OutputType`, `Description`, `Inputs`, `AdditionalOutputs`, `Value`, `CollectionPath`, `CollectionName`, `ParameterId`, `FunctionPath`, `FunctionName`, `FunctionInputs`, `FunctionOutputs`, `Text`, `SizeX`, `SizeY`, `FontSize`, `CommentColor`, `MipValueMode`, `ConstCoordinate`, `SamplerSource`, `AutomaticViewMipBias`, `sizeX`, `sizeY`, `numMips`, `pixelFormat`, `LODGroup`, `CompressionSettings`, `SRGB`, `bNeverStream`, `MipGenSettings`, `TextureMetadata`.

### `duplicate_material`

Copies a material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `outputPath` | string | **required** | Content folder of the copy |
| `assetName` | string | **required** | Name of the copy |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "duplicate_material", "args": {"outputPath": "/Game/Materials", "assetName": "MI_Stone_Red", "path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `newPath`.

### `clone_material`

Copies a material or an instance to a full path.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `dst_path` | string | **required** | Asset to create |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "clone_material", "args": {"dst_path": "/Game/Materials/M_Stone2", "path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `src`, `dst`.

### `compile_material`

Compiles the material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `wait` | boolean | `false` | Wait for the shaders. `status` is then `error` if the material does not compile, with the messages in `compileErrors` |

```json
{"id": "1", "command": "compile_material", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `compileErrors`.

### `save_material`

Writes the asset to the disk.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "save_material", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `path`, `file`.

### `save_all_dirty`

Saves every modified material, instance and function.

No arguments.

```json
{"id": "1", "command": "save_all_dirty", "args": {}}
```

Answer, in `data`: `count`.

### `delete_material`

Deletes the asset, even if it is referenced.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "delete_material", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer: `status` and `message` only.

## Edit a graph

### `add_expression`

Adds a node.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `type_name` | string | **required** | Node type, e.g. `Constant3Vector`, `TextureSample`, `ScalarParameter` |
| `name` | string |  | Parameter name, for parameter nodes. The answer gives the name of the node |
| `position` | object |  | `{"x": -400, "y": 0}` |
| `properties` | object |  | Property name to value, e.g. `{"Constant": "(R=1,G=0,B=0,A=1)"}` |

```json
{"id": "1", "command": "add_expression", "args": {"path": "/Game/Materials/M_Stone", "type_name": "Constant3Vector", "properties": {"Constant": "(R=1,G=0,B=0,A=1)"}}}
```

Answer, in `data`: `name`, `editableName`, `propertyErrors`, `warning`.

### `remove_expression`

Removes a node.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `name` | string | **required** | Node name, given by `get_material` or `add_expression` |

```json
{"id": "1", "command": "remove_expression", "args": {"path": "/Game/Materials/M_Stone", "name": "MaterialExpressionMultiply_0"}}
```

Answer: `status` and `message` only.

### `set_expression_property`

Changes a property of a node.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `expression` | string | **required** | Node name, given by `get_material` or `add_expression` |
| `property` | string | **required** | Property name |
| `value` | string | **required** | Text as the editor copies it |

```json
{"id": "1", "command": "set_expression_property", "args": {"path": "/Game/Materials/M_Stone", "expression": "MaterialExpressionConstant3Vector_0", "property": "Constant", "value": "(R=0,G=1,B=0,A=1)"}}
```

Answer, in `data`: `warning`. Inside them: `expression`.

### `set_custom_node`

Sets the code, the output type and the input pins of a Custom (HLSL) node.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `expression` | string | **required** | Node name, given by `get_material` or `add_expression` |
| `code` | string |  | HLSL code |
| `output_type` | string |  | `float1`, `float2`, `float3`, `float4` or `materialattributes` |
| `inputs` | array |  | Names of the input pins, e.g. `["A", "B"]` |
| `description` | string |  | Title of the node |

```json
{"id": "1", "command": "set_custom_node", "args": {"path": "/Game/Materials/M_Stone", "expression": "MaterialExpressionCustom_0", "code": "return A * 2;", "inputs": ["A"], "output_type": "float3"}}
```

Answer, in `data`: `inputs`, `output_type`. Inside them: `expression`.

### `set_parameter_default`

Changes the default value of a parameter, even inside a function used by the material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |
| `value` | boolean or number or object or string | **required** | Number, boolean, texture path, or `{"R":1,"G":1,"B":1,"A":1}` |
| `type` | string |  | `scalar`, `vector`, `texture` or `switch`, when the name is not enough |

```json
{"id": "1", "command": "set_parameter_default", "args": {"path": "/Game/Materials/M_Stone", "parameter_name": "Tint", "value": {"R": 1, "G": 0.8, "B": 0.2, "A": 1}}}
```

Answer, in `data`: `parameterName`, `kind`.

### `connect_pins`

Connects an output of a node to an input of another one.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `from_expression` | string | **required** | Node that gives the value |
| `to_expression` | string | **required** | Node that receives it, or `MainMaterial` |
| `to_pin` | string | **required** | Input name, e.g. `A`, or a material output with `MainMaterial` |
| `from_pin` | string |  | Output name (`RGB`, `A`) or number. Without it: the first output |

```json
{"id": "1", "command": "connect_pins", "args": {"path": "/Game/Materials/M_Stone", "from_expression": "MaterialExpressionVectorParameter_0", "to_expression": "MaterialExpressionMultiply_0", "to_pin": "A"}}
```

Answer, in `data`: `from`, `to`, `toInput`, `fromOutputIdx`, `warning`.

### `disconnect_pins`

Disconnects an input.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `to_expression` | string | **required** | Node whose input is disconnected, or `MainMaterial` |
| `to_pin` | string | **required** | Input name |

```json
{"id": "1", "command": "disconnect_pins", "args": {"path": "/Game/Materials/M_Stone", "to_expression": "MaterialExpressionMultiply_0", "to_pin": "A"}}
```

Answer: `status` and `message` only.

### `set_output`

Connects a node to an output of the material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `output` | string | **required** | Material output, see the notes |
| `expression` | string | **required** | Node name, given by `get_material` or `add_expression` |
| `output_index` | number | `0` | Which output of the node |

```json
{"id": "1", "command": "set_output", "args": {"path": "/Game/Materials/M_Stone", "output": "BaseColor", "expression": "MaterialExpressionMultiply_0"}}
```

Answer, in `data`: `from`, `to`, `toInput`, `fromOutputIdx`, `warning`. Inside them: `materialPath`, `fromExpression`, `toExpression`, `outputIndex`.

### `graft_output`

Inserts an operation in front of an output that is already connected. Doing it twice with the same tag changes nothing.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `tag` | string | **required** | Your name for this operation |
| `alpha` | object | **required** | Strength: `{"type": "Constant"}`, `ScalarParameter`, `PerInstanceCustomData` or `CollectionParameter`, with their own fields (`value`, `name`, `index`, `collection`, `parameter`) |
| `output` | string | `BaseColor` | Material output |
| `operation` | string | `lerp` | `lerp`, `subtract` or `multiply` |
| `color` | array |  | Target color |
| `factor` | number | `1.0` | Multiplies the strength |
| `save` | boolean | `false` | Also write the asset to the disk |

```json
{"id": "1", "command": "graft_output", "args": {"path": "/Game/Materials/M_Stone", "tag": "season", "alpha": {"type": "Constant", "value": 0.5}}}
```

Answer, next to `status`: `already`, `materialAttributes`, `nodes`, `saved`.

## Build a whole graph

### `build_graph`

Replaces the whole graph of a material or a function in one request, compiles once, and reports the errors.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material or function |
| `nodes` | array | **required** | `[{"id": "tint", "class": "VectorParameter", "x": 0, "y": 0, "props": {"ParameterName": "Tint"}}]` |
| `links` | array |  | `[["tint", "", "mul", "A"]]`: from, output, to, input |
| `outputs` | object |  | Materials only: `{"BaseColor": ["mul", ""]}` |
| `comments` | array |  | `[{"text": "Color", "nodes": ["tint", "mul"]}]` |
| `layout` | string |  | `auto` places the nodes for you |
| `settings` | object |  | Material properties, and `"usages": ["ism"]` |
| `kind` | string |  | `material` or `function`, needed when the asset does not exist |
| `keep_io` | boolean | `true` | Functions: keep the inputs and outputs that have the same name, so that callers stay connected |
| `description` | string |  | Functions: description |
| `save` | boolean | `true` | Also write the asset to the disk |

```json
{"id": "1", "command": "build_graph", "args": {"path": "/Game/Materials/M_Stone", "nodes": [{"id": "tint", "class": "VectorParameter", "props": {"ParameterName": "Tint"}}, {"id": "rough", "class": "ScalarParameter", "props": {"ParameterName": "Roughness", "DefaultValue": 0.6}}], "kind": "material", "outputs": {"BaseColor": ["tint", ""], "Roughness": ["rough", ""]}, "layout": "auto"}}
```

Answer, in `data`: `path`, `kind`, `created`, `nodes`, `links`, `comments`, `saved`, `pixelShaderInstructions`, `vertexShaderInstructions`, `samplers`, `warnings`, `compileErrors`.

### `batch`

Runs several commands in order.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `ops` | array | **required** | `[{"command": "add_expression", "path": "...", ...}, ...]` |
| `stop_on_error` | boolean | `true` | Stop at the first error |

```json
{"id": "1", "command": "batch", "args": {"ops": [{"command": "compile_material", "path": "/Game/Materials/M_Stone"}]}}
```

Answer, in `data`: `results`, `ok`, `errors`, `failedAt`, `plugin`, `version`, `connectPinsAcceptsNodeId`, `setParameterDefault`, `commands`, `buildGraph`, `autoLayout`, `jsonlLog`, `widgetAudit`, `naniteAutoFix`, `subgraphCopyPaste`, `mpcEditing`, `duplicate`, `referenceAnalysis`, `batchUsageFlag`, `saveAllDirty`, `substrate`, `substrateEnabledRuntime`, `batch`, `dryRun`, `miMutations`, `auditFix`, `thumbnailStub`, `directoryWatcher`, `pollIntervalMs`, `materialEditingLibraryIntegration`, `createMaterialInstance`, `layoutGraph`, `childInstances`, `usageFlagsWriter`, `diff`, `functionEditing`, `visualOrganization`, `fieldAliasing`, `auditMaterial`, `materialInstance`, `hlslDump`, `shaderMaps`, `allUsageFlags`, `allOutputs`, `staticParams`, `mpcRefs`, `functionCallInspect`, `textureMetadata`, `comments`. Next to `status`: `dryRun`, `request`. Inside them: `status`, `message`.

## Tidy and check

### `layout_graph`

Arranges the nodes of a material. Comment boxes are kept as groups.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "layout_graph", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `nodeCount`, `groups`.

### `wrap_in_comment`

Puts nodes in a comment box.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `nodeNames` | array | **required** | Names of the nodes |
| `text` | string | `Comment` | Title of the box |

```json
{"id": "1", "command": "wrap_in_comment", "args": {"path": "/Game/Materials/M_Stone", "nodeNames": ["MaterialExpressionMultiply_0"]}}
```

Answer, in `data`: `commentName`, `wrappedCount`.

### `add_named_reroute`

Adds a named reroute node.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `name` | string | **required** | Name of the reroute |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `posX` | number |  | Position in the graph |
| `posY` | number |  | Position in the graph |

```json
{"id": "1", "command": "add_named_reroute", "args": {"name": "Health", "path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `name`, `displayName`.

### `audit_material`

Lists problems: unused nodes, unconnected pins, duplicate parameters, Nanite incompatibilities, missing outputs.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "audit_material", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `findings`, `errors`, `warnings`, `totalNodes`. Inside them: `severity`, `code`, `message`, `node`, `nodeType`, `hint`.

### `audit_fix`

Deletes the unused nodes. Comments and named reroutes are kept.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "audit_fix", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `removed`.

### `diff_material`

Differences between two materials: nodes, outputs and usages.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `pathA` | string | **required** | First material |
| `pathB` | string | **required** | Second material |

```json
{"id": "1", "command": "diff_material", "args": {"pathA": "/Game/Materials/M_Stone", "pathB": "/Game/Materials/M_Stone2"}}
```

Answer, in `data`: `nodesAdded`, `nodesRemoved`, `outputChanged`, `usageChanged`. Inside them: `output`, `before`, `after`, `flag`.

### `rewrite_for_nanite`

Rewires `PerInstanceCustomData` nodes that go through a `VertexInterpolator`, which Nanite does not support.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "rewrite_for_nanite", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `rewired`, `removed`.

### `render_thumbnail`

Reserved. Answers `implemented: false`. See the notes.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "render_thumbnail", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `materialPath`, `size`, `requestedOutput`, `implemented`.

## Settings and usages

### `set_material_settings`

Changes the settings of a material. Only what you give is changed.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `domain` | string |  | `Surface`, `DeferredDecal`, `LightFunction`, `Volume`, `PostProcess`, `UserInterface` |
| `blend_mode` | string |  | `Opaque`, `Masked`, `Translucent`, `Additive`, `Modulate`, `AlphaComposite`, `AlphaHoldout` |
| `shading_model` | string |  | `DefaultLit`, `Unlit`, `Subsurface`, `PreintegratedSkin`, `ClearCoat`, `SubsurfaceProfile`, `TwoSidedFoliage`, `Hair`, `Cloth`, `Eye`, `SingleLayerWater`, `ThinTranslucent` |
| `two_sided` | boolean |  | Draw both sides |
| `castDynamicShadowAsMasked` | boolean |  | Shadows of a translucent material as if it were masked |
| `useMaterialAttributes` | boolean |  | Use the single `MaterialAttributes` output |

```json
{"id": "1", "command": "set_material_settings", "args": {"path": "/Game/Materials/M_Stone", "blend_mode": "Masked", "two_sided": true}}
```

Answer: `status` and `message` only.

### `set_usage_flag`

Allows or forbids a use of the material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `flag` | string | **required** | `nanite`, `ism`, `skeletalmesh`, `particlesprites`, `beamtrails`, `meshparticles`, `niagarasprites`, `niagararibbons`, `niagarameshparticles`, `geometrycache`, `staticlighting`, `morphtargets`, `splinemeshes`, `geometrycollections`, `clothing`, `water`, `hairstrands`, `lidarpointcloud`, `virtualheightfieldmesh`, `volumetriccloud`, `heterogeneousvolumes` |
| `value` | boolean | **required** | New value |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "set_usage_flag", "args": {"flag": "nanite", "value": true, "path": "/Game/Materials/M_Stone"}}
```

Answer: `status` and `message` only.

### `batch_set_usage_flag`

Same thing for several materials.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `materialPaths` | array | **required** | Material assets |
| `flag` | string | **required** | Usage name, see `set_usage_flag` |
| `value` | boolean | **required** | New value |

```json
{"id": "1", "command": "batch_set_usage_flag", "args": {"materialPaths": ["/Game/Materials/M_Stone"], "flag": "nanite", "value": true}}
```

Answer, in `data`: `applied`, `failed`.

## Material instances

### `create_material_instance`

Creates an instance of a material.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `parentPath` | string | **required** | Parent material or instance |
| `outputPath` | string | **required** | Content folder |
| `assetName` | string | **required** | Name of the instance |

```json
{"id": "1", "command": "create_material_instance", "args": {"parentPath": "/Game/Materials/M_Stone", "outputPath": "/Game/Materials", "assetName": "MI_Stone_Red"}}
```

Answer, in `data`: `path`, `name`, `parent`.

### `get_material_instance`

Parents, overridden values and static switches of an instance.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_material_instance", "args": {"path": "/Game/Materials/MI_Stone_Red"}}
```

Answer, next to `status`: `instanceName`, `instancePath`, `parentChain`, `scalarOverrides`, `vectorOverrides`, `textureOverrides`, `staticSwitches`, `resolvedScalars`, `naniteOverride`. Inside them: `path`, `name`, `class`, `value`, `R`, `G`, `B`, `A`, `texture`, `bOverride`, `resolvedValue`.

### `get_child_instances`

Every instance that derives from a material, directly or not.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_child_instances", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `children`, `count`. Inside them: `path`, `name`, `class`.

### `find_instances_by_parent`

Instances of a folder whose direct parent is one of the given materials.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `folder` | string | **required** | Content folder, with its subfolders |
| `parents` | array | **required** | Material assets |

```json
{"id": "1", "command": "find_instances_by_parent", "args": {"folder": "/Game/Example", "parents": ["/Game/Materials/M_Stone"]}}
```

Answer, in `data`: `instances`, `count`, `scanned`. Inside them: `path`, `parent`.

### `set_mi_scalar`

Overrides a number.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `value` | number | **required** | New value |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |

```json
{"id": "1", "command": "set_mi_scalar", "args": {"value": 1.0, "path": "/Game/Materials/MI_Stone_Red", "parameter_name": "Roughness"}}
```

Answer: `status` and `message` only.

### `set_mi_vector`

Overrides a color or a vector.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |
| `value` | array or object | **required** | `{"R":1,"G":0.8,"B":0.2,"A":1}` or `[1, 0.8, 0.2, 1]` |

```json
{"id": "1", "command": "set_mi_vector", "args": {"path": "/Game/Materials/MI_Stone_Red", "parameter_name": "Tint", "value": {"R": 1, "G": 0.8, "B": 0.2, "A": 1}}}
```

Answer: `status` and `message` only.

### `set_mi_texture`

Overrides a texture.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `texture` | string | **required** | Texture asset |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |

```json
{"id": "1", "command": "set_mi_texture", "args": {"texture": "/Game/Textures/T_Stone", "path": "/Game/Materials/MI_Stone_Red", "parameter_name": "Albedo"}}
```

Answer: `status` and `message` only.

### `set_mi_static_switch`

Overrides a static switch.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `value` | boolean | **required** | New value |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |

```json
{"id": "1", "command": "set_mi_static_switch", "args": {"value": true, "path": "/Game/Materials/MI_Stone_Red", "parameter_name": "UseMoss"}}
```

Answer: `status` and `message` only.

### `set_mi_base_property`

Overrides a base property, or gives it back to the parent.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `property` | string | **required** | `EnableTessellation`, `TwoSided`, `OpacityMaskClipValue`, `MaxWorldPositionOffsetDisplacement`, `DisplacementMagnitude`, `DisplacementCenter` |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `value` | boolean or number | `false` | Needed, unless `override` is `false` |
| `override` | boolean | `true` | `false` gives the property back to the parent |
| `save` | boolean | `false` | Also write the asset to the disk |

```json
{"id": "1", "command": "set_mi_base_property", "args": {"property": "TwoSided", "path": "/Game/Materials/MI_Stone_Red"}}
```

Answer, next to `status`: `tessellationEffective`, `saved`.

### `set_mi_parent`

Gives the instance another parent and keeps its overrides.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `parentPath` | string | **required** | New parent |
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `save` | boolean | `false` | Also write the asset to the disk |

```json
{"id": "1", "command": "set_mi_parent", "args": {"parentPath": "/Game/Materials/M_Stone", "path": "/Game/Materials/MI_Stone_Red"}}
```

Answer, next to `status`: `changed`, `previousParent`, `saved`.

### `clear_mi_override`

Removes the override of a parameter, which takes the value of the parent again.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `parameter_name` | string | **required** | Name of the parameter |
| `type` | string | `auto` | Kind of parameter, when several have the same name |

```json
{"id": "1", "command": "clear_mi_override", "args": {"path": "/Game/Materials/MI_Stone_Red", "parameter_name": "Tint"}}
```

Answer, in `data`: `removed`.

### `save_material_instance`

Writes the instance to the disk.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "save_material_instance", "args": {"path": "/Game/Materials/MI_Stone_Red"}}
```

Answer, in `data`: `path`, `file`.

## Material functions

### `list_functions`

Every material function known to the project.

No arguments.

```json
{"id": "1", "command": "list_functions", "args": {}}
```

Answer, in `data`: `functions`, `count`. Inside them: `path`, `name`.

### `get_function`

Nodes of a function.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `function_path` | string | **required** | Material function asset |

```json
{"id": "1", "command": "get_function", "args": {"function_path": "/Game/Materials/MF_Noise"}}
```

Answer, in `data`: `nodes`. Next to `status`: `functionName`, `functionPath`, `description`, `nodeCount`. Inside them: `name`, `type`, `posX`, `posY`.

### `add_function_expression`

Adds a node to a function.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `type_name` | string | **required** | Node type |
| `function_path` | string | **required** | Material function asset |
| `posX` | number |  | Position in the graph |
| `posY` | number |  | Position in the graph |

```json
{"id": "1", "command": "add_function_expression", "args": {"type_name": "Constant3Vector", "function_path": "/Game/Materials/MF_Noise"}}
```

Answer, in `data`: `name`, `type`.

### `remove_function_expression`

Removes a node from a function.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `function_path` | string | **required** | Material function asset |
| `name` | string | **required** | Node name, given by `get_material` or `add_expression` |

```json
{"id": "1", "command": "remove_function_expression", "args": {"function_path": "/Game/Materials/MF_Noise", "name": "MaterialExpressionMultiply_0"}}
```

Answer: `status` and `message` only.

### `connect_function_pins`

Connects two nodes of a function.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `from_expression` | string | **required** | Node that gives the value |
| `to_expression` | string | **required** | Node that receives it |
| `to_pin` | string | **required** | Input name |
| `function_path` | string | **required** | Material function asset |
| `from_pin` | string |  | Output name |

```json
{"id": "1", "command": "connect_function_pins", "args": {"from_expression": "MaterialExpressionVectorParameter_0", "to_expression": "MaterialExpressionMultiply_0", "to_pin": "A", "function_path": "/Game/Materials/MF_Noise"}}
```

Answer: `status` and `message` only.

### `layout_function_graph`

Arranges the nodes of a function.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material function asset |

```json
{"id": "1", "command": "layout_function_graph", "args": {"path": "/Game/Materials/MF_Noise"}}
```

Answer, in `data`: `nodeCount`, `groups`.

### `save_function`

Writes the function to the disk.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `function_path` | string | **required** | Material function asset |

```json
{"id": "1", "command": "save_function", "args": {"function_path": "/Game/Materials/MF_Noise"}}
```

Answer: `status` and `message` only.

## Parameter collections

### `get_mpc`

Parameters of a collection, with their default values.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `collectionPath` | string | **required** | Material parameter collection asset |

```json
{"id": "1", "command": "get_mpc", "args": {"collectionPath": "/Game/Materials/MPC_World"}}
```

Answer, in `data`: `scalars`, `vectors`. Next to `status`: `collectionPath`, `name`. Inside them: `default`, `R`, `G`, `B`, `A`.

### `set_mpc_scalar`

Changes the default value of a number.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `value` | number | **required** | New value |
| `collectionPath` | string | **required** | Material parameter collection asset |
| `parameter_name` | string | **required** | Name of the parameter |

```json
{"id": "1", "command": "set_mpc_scalar", "args": {"value": 1.0, "collectionPath": "/Game/Materials/MPC_World", "parameter_name": "Wetness"}}
```

Answer: `status` and `message` only.

### `set_mpc_vector`

Changes the default value of a vector.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `collectionPath` | string | **required** | Material parameter collection asset |
| `parameter_name` | string | **required** | Name of the parameter |
| `value` | object | **required** | `{"R":1,"G":1,"B":1,"A":1}` |

```json
{"id": "1", "command": "set_mpc_vector", "args": {"collectionPath": "/Game/Materials/MPC_World", "parameter_name": "Tint", "value": {"R": 1, "G": 1, "B": 1, "A": 1}}}
```

Answer: `status` and `message` only.

## Copy part of a graph

### `copy_subgraph`

Returns some nodes and the links between them as JSON.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `nodeNames` | array | **required** | Names of the nodes |

```json
{"id": "1", "command": "copy_subgraph", "args": {"path": "/Game/Materials/M_Stone", "nodeNames": ["MaterialExpressionMultiply_0"]}}
```

Answer, next to `status`: `subgraph`. Inside them: `name`, `type`, `dx`, `dy`, `properties`, `from`, `to`, `toInput`, `fromOutput`, `nodes`, `edges`, `R`, `G`, `B`, `A`, `Constant`, `ParameterName`, `DefaultValue`, `SamplerType`, `Texture`, `SceneTextureId`, `ConstA`, `ConstB`, `ConstAlpha`, `EqualsThreshold`, `MinDefault`, `MaxDefault`, `SpeedX`, `SpeedY`, `Scale`, `Levels`, `DataIndex`, `ConstDefaultValue`, `CoordinateIndex`, `UTiling`, `VTiling`, `TransformSourceType`, `TransformType`, `ConstExponent`, `Code`, `OutputType`, `Description`, `Inputs`, `AdditionalOutputs`, `Value`, `CollectionPath`, `CollectionName`, `ParameterId`, `FunctionPath`, `FunctionName`, `FunctionInputs`, `FunctionOutputs`, `Text`, `SizeX`, `SizeY`, `FontSize`, `CommentColor`, `MipValueMode`, `ConstCoordinate`, `SamplerSource`, `AutomaticViewMipBias`, `path`, `sizeX`, `sizeY`, `numMips`, `pixelFormat`, `LODGroup`, `CompressionSettings`, `SRGB`, `bNeverStream`, `MipGenSettings`, `TextureMetadata`.

### `paste_subgraph`

Adds the result of `copy_subgraph` to another material, and gives the new node names.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `subgraph` | object | **required** | Field `subgraph` of the answer of `copy_subgraph` |
| `posX` | number | `0` | Position in the graph |
| `posY` | number | `0` | Position in the graph |

```json
{"id": "1", "command": "paste_subgraph", "args": {"path": "/Game/Materials/M_Stone", "subgraph": {"nodes": [], "edges": []}}}
```

Answer, in `data`: `nameMapping`, `nodesPasted`, `edgesConnected`.

## Substrate

### `is_substrate_enabled`

Tells whether the project uses Substrate.

No arguments.

```json
{"id": "1", "command": "is_substrate_enabled", "args": {}}
```

Answer, in `data`: `enabled`.

### `list_substrate_nodes`

Substrate node types, with their kind.

No arguments.

```json
{"id": "1", "command": "list_substrate_nodes", "args": {}}
```

Answer, in `data`: `nodes`, `count`, `substrateEnabled`. Inside them: `className`, `shortName`, `kind`.

### `set_substrate_output`

Connects a Substrate node to the `FrontMaterial` output.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |
| `expression` | string | **required** | Node name, given by `get_material` or `add_expression` |
| `output_index` | number | `0` | Which output of the node |

```json
{"id": "1", "command": "set_substrate_output", "args": {"path": "/Game/Materials/M_Stone", "expression": "MaterialExpressionMultiply_0"}}
```

Answer, in `data`: `from`, `fromClass`, `fromOutputIdx`.

### `get_substrate_output`

Node connected to the `FrontMaterial` output.

| Argument | Type | Default | Meaning |
|---|---|---|---|
| `path` | string | **required** | Material asset, e.g. `/Game/Materials/M_Stone` |

```json
{"id": "1", "command": "get_substrate_output", "args": {"path": "/Game/Materials/M_Stone"}}
```

Answer, in `data`: `connected`, `expressionName`, `expressionClass`, `outputIndex`, `substrateEnabled`.

## Plugin

### `get_version`

Name, version, number of commands and features.

No arguments.

```json
{"id": "1", "command": "get_version", "args": {}}
```

Answer, in `data`: `plugin`, `version`, `connectPinsAcceptsNodeId`, `setParameterDefault`, `commands`, `buildGraph`, `autoLayout`, `jsonlLog`, `widgetAudit`, `naniteAutoFix`, `subgraphCopyPaste`, `mpcEditing`, `duplicate`.
