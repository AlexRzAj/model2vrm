![Model2VRM: 3D model in, VRM avatar out](docs/banner.png)

**English** · [Español](README.es.md)

# Model2VRM

A free Blender add-on that turns a humanoid 3D model into a VRM avatar for VSeeFace and other VTuber apps.
If the model has no bones, it builds them. No Unity, no UniVRM and no internet needed.

> **Beta.** It works on many different models, but not on every one. Always check the result, and please [report](../../issues) the models that fail.

![Demo: a mesh without bones gets a skeleton, a face and starts dancing](docs/demo.gif)

## What it does

- **Opens** `.blend`, `.fbx`, `.obj`, `.dae` and `.glb`, and looks for lost textures nearby.
- **Bones:** recognizes Mixamo, Rigify, VRoid, Unreal, 3ds Max Biped and unnamed rigs. If there are none, it creates the skeleton and the weights.
- **Face:** moves the eyelids and lips your model already has, or uses its shape keys and face sheets.
- **Physics:** hair, skirts, ribbons, capes and tails, with body collisions.
- **Export:** T-pose, toon shading, outline, thumbnail and model info, as VRM 0.x, VRM 1.0 or both at once.
- **Your file is safe:** the export works on a temporary copy.

![Expressions exported from the model's own shape keys](docs/expressions.png)

## Install

You need Blender 4.2 or newer.

1. Download `model2vrm-x.x.x.zip` from [Releases](../../releases). Do not unzip it.
2. In Blender, open **Edit > Preferences > Get Extensions**.
3. Open the arrow menu at the top right, choose **Install from Disk** and pick the zip.
4. In the 3D view press **N** and open the **VRM** tab. The last button switches between English and Spanish.

## Use

| | Button | What happens |
|---|---|---|
| 1 | **Open model** | Loads the file. Skip it if your model is already open. |
| 2 | **Create skeleton** | Only shows up when the model has no bones. |
| 3 | **Optional extras** | Everything is off. Check only what you want to add, then press **Add what is checked**. |
| 4 | **2. Check** | Lists what will be exported and runs the movement test. |
| 5 | **3. Export VRM** | Saves the `.vrm`. Pick the version in **Format**, right below. |

If your model already has bones, press **1. Detect** instead of step 2.

**For the best result** the character should stand up, face forward (Front view) and keep the arms away from the body, in T-pose or A-pose.

### The movement test

**2. Check** bends a copy of your model in 8 poses: arms down, arms up, elbows, crouch, one side at a time, head and waist.
Each body area gets **good**, **check** or **bad**. Press **Show** and Blender puts your model in the pose that fails, with the problem vertices selected.

If something fails, **Fix what can be fixed** corrects the weights, tests again and keeps only the changes that help. The shape of the model does not change, and Ctrl+Z undoes it.

### Together with VRM format

With the [VRM format](https://extensions.blender.org/add-ons/vrm/) extension installed, **Send data to VRM format** fills its **Meta**, **Humanoid** and **Spring Bone** panels before you export. Change what you want there and Model2VRM exports with those values.

After exporting, **Open the VRM in Blender** shows the result in its own scene. If you have the [VRM format](https://extensions.blender.org/add-ons/vrm/) extension, the bones, expressions, physics and materials of the VRM can then be edited in its panels, and **Check with VRM format** runs its own check. It is optional: Model2VRM exports without it.

It finds:

- cloth or skin that stretches too much,
- seams that open,
- parts that follow the wrong bone, like a collar that turns with the head.

It does not tell you if a pose looks natural, and it can miss stiff joints. Your eyes still have the last word.

### Which format should I pick?

- **VRM 0.x** (default): VSeeFace only opens this one, and almost every other app reads it too.
- **VRM 1.0**: the newer standard, for apps such as Warudo and VNyan.
- **Both**: saves `name.vrm` (0.x) and `name_vrm1.vrm` (1.0).

## How it decides

![Diagram of the decisions the add-on makes](docs/how-it-decides.png)

### Optional extras

If your model does not have something, Model2VRM does not add it unless you ask. In **Optional extras** you can turn on:

- **Blink** and **Mouth**, separately: they move the eyelids and lips the model already has, or use the closed eyes and mouths drawn in its own texture. If it has none, you can also try new ones.
- **Hair physics:** for models with bones whose hair is fixed to the head. It creates bone chains for the hanging hair and leaves the rest alone.

Check how they look, and undo with Ctrl+Z if you do not like them.

## Known limits

- Skeletons it creates have no finger bones.
- Models that already have bones do not get new skirt, cape or tail bones. You can still mark existing ones as physics.
- Models without bones must stand in T-pose or A-pose. It cannot undo a dramatic pose.
- Above about 250,000 vertices, creating a skeleton gets slow. Reduce the model first with Decimate.
- Humanoids only: no four-legged characters.
- Procedural materials, hair particles and simulations cannot be stored in a VRM. Bake them first.
- Eyes painted on a curved surface stay still.

If you need to import VRM files or full manual control, use the excellent [VRM Add-on for Blender](https://github.com/saturday06/VRM-Addon-for-Blender).

## Respect the artists

Only convert models you made or have permission to use, and read their license before streaming with them or sharing the result.

## How it was made

Model2VRM was designed and tested by [ReeseTart](https://vgen.co/ReeseTart), a VTuber and design student from Ecuador. The code was written with Claude, an AI by Anthropic, and refined model by model.
Alex, the character in the images, is an original character by ReeseTart. The images of Alex are not covered by the GPL: all rights reserved.

## License

Code: [GPL-3.0-or-later](LICENSE). Avatars you export are yours; this license does not apply to them.
