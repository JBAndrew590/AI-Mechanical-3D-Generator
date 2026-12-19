# Mechanical 3D modeling with ChatGPT and Blender

**Jonathan Benito Andrew** · Python · [Blender](https://www.blender.org/) · MCP Bridge 0.1.1

I use ChatGPT to turn dimensions and component descriptions from mechanical brochures into modeling instructions. The Blender bridge handles the next step. It validates commands, queues them for Blender’s main thread, and creates editable objects.

![Motor with a blue finned housing, copper collars and a steel shaft](motor.png)

## A motor built in 33 commands

[Download the Blender scene](https://github.com/JBAndrew590/AI-Mechanical-3D-Generator/raw/refs/heads/main/motor.blend) · [Inspect the demo](demo.py) · [Read the run log](run.log)

The test starts with an empty scene. A Python client sends authenticated requests to the bridge on localhost. Each request creates one component, so the cooling fins, bolts and shaft can be edited separately.

| Assembly | Objects |
| --- | ---: |
| Housing and cooling fins | 15 |
| Collars, end bells and feet | 6 |
| Faceplate, hub, bearing and shaft | 4 |
| Hex bolts | 8 |
| **Total** | **33** |

All 33 requests returned HTTP 200. The script checked the object count, applied materials and bevels directly through Blender Python, saved the scene and rendered it in Cycles.

The demo uses illustrative dimensions. It tests the bridge independently of ChatGPT, the external MCP client and brochure interpretation. It does not establish manufacturer tolerances or mechanical performance.

## Reproduce the test

This showcase includes the client script and scene. The bridge source is distributed separately. You can inspect the saved scene without installing the bridge.

Use a disposable working folder. Extract the original bridge 0.1.1 ZIP alongside demo.py so that blender_chatgpt_bridge/__init__.py sits one directory below the script. Run this from the folder with Blender on your PATH.

~~~sh
blender --background --factory-startup --python-exit-code 1 --python demo.py
~~~

The script starts a temporary loopback server with a fresh token, processes the command queue manually, then stops the server. It replaces motor.blend and motor.png in the working folder. Keep any edits in a separate copy.

The test ran in Blender 4.3.2 through direct Python import. The add-on declares Blender 5.1.0 as its minimum version. Installation through the Blender interface was not tested.
