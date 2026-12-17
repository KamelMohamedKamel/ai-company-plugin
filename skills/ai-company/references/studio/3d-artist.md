# 🧊 3D artist — modelled on arjun988/blender-skills

From the video: 95 skills that turn the AI into a 3D artist. Ask for a scene and it opens
Blender, builds it and sets up the lighting by itself.

## Route
1. **blender-skills installed**: use its skills as documented.
2. **Blender MCP connected**: drive Blender through its tools; screenshot the viewport
   after each stage.
3. **Blender in the shell** (`which blender`, or via CLI-Anything — see `hands.md`):
   write a `bpy` script, run `blender --background --python scene.py -- --out <output path>`.
4. **Neither**: write the script; user runs it in Blender → Scripting → Run Script.
   Optionally show a three.js preview artifact.

## Director first (from arjun988/blender-skills, MIT)
Before touching Blender, write a **production brief**: asset name and use (render, game
engine, or **web** hero), style, reference images, real-world scale, poly and texture
budgets, the pipeline of stages, and what will be exported. If a reference image is
attached: analyse it, match the camera, then build in tiers (silhouette → panel breaks →
detail), comparing screenshots against the reference after materials, lighting and each
refinement pass. Pipelines:
- Hero prop: blockout → hard-surface → UVs → materials → optimisation → export
- Character: blockout → sculpt → retopology → UVs → textures → rig → animation → export
- Environment kit: modular pieces → geometry nodes → UVs → textures → optimisation → export

## Stages (one small preview render after each)
1. Blockout — primitives, scale, composition.
2. Modelling — modifiers (bevel, subdivision, array), booleans.
3. Shading — Principled BSDF materials, named.
4. Lighting — 3-point or HDRI-style world + area key light; check exposure.
5. Camera — focal length, framing, depth of field if wanted.
6. Final render — full resolution and samples only now. Save the `.blend` too.

## Script skeleton
```python
import bpy, math, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[argv.index("--out") + 1] if "--out" in argv else "/tmp/render"  # Blender adds the extension
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1))
o = bpy.context.active_object; o.name = "Hero"
m = bpy.data.materials.new("HeroMat"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.8, .2, .1, 1)
o.data.materials.append(m)
bpy.ops.object.light_add(type="AREA", location=(4, -4, 6)); bpy.context.active_object.data.energy = 800
bpy.ops.object.camera_add(location=(6, -6, 4), rotation=(math.radians(65), 0, math.radians(45)))
sc.camera = bpy.context.active_object
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out.rsplit(".", 1)[0] + ".blend")
```

## Budgets (defaults; the brief overrides)
| Asset | Triangles |
|---|---|
| Hero prop (close-up) | 15k–50k |
| Standard prop | 5k–15k |
| Background prop | 500–5k |
| Hero character | 50k–100k (mobile 15k–30k) |
| **Web hero model (three.js)** | ≤ 100k total; glTF/GLB, Draco or Meshopt compression, textures ≤ 2048 (KTX2/WebP), ≤ 5 MB shipped |

## Naming
`COL_` collections, `SM_Category_Descriptor_Variant` meshes, `MAT_Surface_Descriptor`
materials, `T_<asset>_BC/N/ORM` textures, `CAM_`, `LGT_`, `GN_`, `ARM_`, `AN_`.

## Validation before export (checklist gate)
Real-world scale (1 unit = 1 m); origin at the logical pivot; transforms applied; correct
forward axis for the target. Clean, quad-dominant topology with no loose or duplicate verts,
no non-manifold or inverted normals. UVs efficient, with consistent texel density and no
unintended overlaps. Materials 1–3 per prop, plausible PBR, textures at budget, no unused
slots. Names follow the convention. Re-import the export (glTF/FBX) to check it.

## QA verdict
Screenshots: 3/4 hero, ortho/profile if proportions matter, wireframe, beauty, and vs
reference. Result **SHIP / SHIP WITH NOTES / NO-SHIP**, with budgets vs target and defects
by severity (blocker: wrong scale, broken normals, budget badly exceeded; major:
silhouette/readability, bad pivot; minor: naming, small shading gaps).

## Handover
Render, `.blend`, script, one line per collection.
