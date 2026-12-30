# How it works

## The parts

```mermaid
flowchart LR
    subgraph Outside[Outside Unreal]
        S[Your script]
        A[AI assistant]
    end
    subgraph Folder["Saved/MaterialBridge"]
        Q[material_request.json]
        R[material_response.json]
    end
    subgraph Editor[Unreal Editor]
        W[MaterialBridge]
        C["Edits the graph, then lets the Unreal material compiler do its work"]
        O["Materials, instances, functions, collections"]
    end
    S --> Q
    A --> Q
    Q --> W
    W --> C --> O
    W --> R
    R --> S
    R --> A
```

The plugin is an editor module in C++. It uses the functions of the Unreal Editor itself, and adds nothing to your game.

## One request

```mermaid
sequenceDiagram
    participant Y as Script or assistant
    participant F as Saved folder
    participant P as MaterialBridge
    participant E as Unreal Editor
    Y->>F: write material_request.json
    P->>F: sees the request (folder watcher)
    P->>F: write material_ack.json
    P->>E: run the command
    E-->>P: result or error
    P->>F: write material_response.json
    P->>F: delete the request
    Y->>F: read the answer with the same id
```

## What can happen

```mermaid
flowchart TD
    A[Request] --> B{Valid JSON and known command?}
    B -- no --> X[status: error]
    B -- yes --> D{Arguments and asset found?}
    D -- no --> X
    D -- yes --> E[Command runs]
    E --> F{Success?}
    F -- no --> X
    F -- yes --> G[status: ok]
```

An error never changes the format of the answer: `message` always says what went wrong.

## Commands by family

```mermaid
mindmap
  root((MaterialBridge))
    Read a material
      get_material
      get_material_settings
      list_parameters
      list_materials
      list_expression_types
      get_referenced_assets
      find_materials_using_texture
      get_shader_maps
      get_hlsl_source
    Create, save, delete
      create
      import
      export
      duplicate_material
      clone_material
      compile_material
      save_material
      save_all_dirty
      delete_material
    Edit a graph
      add_expression
      remove_expression
      set_expression_property
      set_custom_node
      set_parameter_default
      connect_pins
      disconnect_pins
      set_output
      graft_output
    Build a whole graph
      build_graph
      batch
    Tidy and check
      layout_graph
      wrap_in_comment
      add_named_reroute
      audit_material
      audit_fix
      diff_material
      rewrite_for_nanite
      render_thumbnail
    Settings and usages
      set_material_settings
      set_usage_flag
      batch_set_usage_flag
    Material instances
      create_material_instance
      get_material_instance
      get_child_instances
      find_instances_by_parent
      set_mi_scalar
      set_mi_vector
      set_mi_texture
      set_mi_static_switch
      set_mi_base_property
      set_mi_parent
      clear_mi_override
      save_material_instance
    Material functions
      list_functions
      get_function
      add_function_expression
      remove_function_expression
      connect_function_pins
      layout_function_graph
      save_function
    Parameter collections
      get_mpc
      set_mpc_scalar
      set_mpc_vector
    Copy part of a graph
      copy_subgraph
      paste_subgraph
    Substrate
      is_substrate_enabled
      list_substrate_nodes
      set_substrate_output
      get_substrate_output
    Plugin
      get_version
```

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
