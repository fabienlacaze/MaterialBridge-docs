# Material Bridge

**Read, build and edit material graphs, instances, functions and parameter collections from a script or an AI assistant.**

```mermaid
flowchart LR
    A[Script or AI assistant] -- "request (JSON file)" --> B[MaterialBridge in the Unreal Editor]
    B --> C[Materials, instances, functions, collections]
    B -- "answer (JSON file)" --> A
```

## What it does

- Read a whole graph as JSON, add nodes, connect pins, set outputs
- Build a complete graph in one request, laid out automatically
- Create and edit material instances, functions and parameter collections
- Find problems: unused nodes, unconnected pins, Nanite incompatibilities
- Compare, duplicate, copy part of a graph into another material
- Find the materials that use a texture, or the instances of a parent

## What you can ask your AI assistant

- *"Create a red metallic material with a roughness parameter."*
- *"Which nodes of M_Terrain are not used?"*
- *"Make fifty instances of M_Building, each with its own tint."*

The plugin does not include an assistant. It works with any tool that can read and write files on your computer, and with your own scripts.

## Example

```python
M = "/Game/Materials/M_Red"
send("create", path=M, nodes=[])
color = send("add_expression", path=M, type_name="Constant3Vector", properties={"Constant": "(R=1,G=0,B=0,A=1)"})["name"]
send("set_output", path=M, output="BaseColor", expression=color)
send("compile_material", path=M, wait=True)
send("save_material", path=M)
```

`send` is a function of 25 lines, given in [Getting started](Docs/Getting-Started.md).

## Documentation

| Page | Content |
|---|---|
| [Getting started](Docs/Getting-Started.md) | install, first request, Python client, use with an AI assistant |
| [API reference](Docs/Commands.md) | the 69 commands, with their arguments, answers and an example |
| [How it works](Docs/How-It-Works.md) | diagrams: parts, exchange, errors |
| [Protocol](Docs/Protocol.md) | files, request and answer formats |
| [Troubleshooting](Docs/Troubleshooting.md) | common problems and questions |

## Requirements

Unreal Engine 5.7, Windows 64-bit. Editor only: nothing is added to a packaged game. No network port is opened. Works without any other plugin.

## Support

Questions and problems: [open an issue](https://github.com/fabienlacaze/MaterialBridge-docs/issues).

This repository holds the documentation only. The plugin itself is distributed on Fab, under the Fab Standard License (release in preparation).
