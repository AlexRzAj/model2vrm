# Changelog

## 2.13.2

- Fixed: **Add what is checked** failed on models that already bring their own blink and mouth but no hair physics.
- Models with a single open-mouth shape key: the other vowels use it too, opening less. Before, the mouth only moved with that one vowel.
- **Create skeleton**: a lined jacket keeps its lining inside at the armpit, and the links of a chain move together.

## 2.13.1

- **Create skeleton**: a jacket that reaches the shoulders is no longer taken for a skirt, so the torso bends with the spine.
- **Create skeleton**: eye bones go to the pupils when the face has other pieces named like an eye (expression sheets, blinks).
- Gaze made with shape keys and no eye bones was almost invisible: it now reaches its limit at 30 degrees instead of 90.

## 2.13.0

- **Animation rigs**: a mouth that changes its drawing with a controller (UV Warp driven by a bone) now travels to the VRM. Check **Mouth** and the vowels are picked from the model's own drawings.
- Gaze made with one shape key per axis (`Look_X`, `Mirada_Y`...) is exported as look left, right, up and down.
- Drawn mouths with skin painted behind them are measured correctly, and a closed mouth with a fang is no longer taken for an open one.

## 2.12.1

- Fixed: flat eyes turned in place instead of looking around. If the model has its own shape keys to move each eye (`L left`, `R left`, `L up`...), those are used for the gaze.
- **Optional extras** says under each option what it will do. If the model only has a drawn mouth or eyes, there is a single option: put new ones on top. What the model already has is no longer listed as an option.

## 2.12.0

- **Blink and mouth are now two separate options**, each with its own "make new ones" box, which only appears when the model has nothing of its own.
- **Face sheets**: when a texture has the whole face drawn several times, the closed eyes, winks and open mouth in it are used for blink and talking.
- Fixed: a texture shared by many parts could be taken for a face sheet, which broke the face. Detecting a model no longer changes it.
- Fixed: hair physics could take part of the face with it.
- `Cerrado` and `Ojos cerrados` are recognized as blink.
- Detection is much faster on models with very large textures.

## 2.11.0

- **Less hair clipping**: the torso and shoulders now get collision spheres that follow the clothes, so long hair rests on them instead of going through.
- **Optional extras** shows what the model already has (blink, mouth, hair physics) and whether it has eyelids or lips to move, so there is no guessing.
- **Send data to VRM format** also fills Spring Bone: springs and colliders, in 0.x and 1.0. Changes made there are exported. Hair added later is included the next time the button is pressed.

## 2.10.0

- **Send data to VRM format**: fills the info and humanoid bones in the VRM format panels, on your model and before exporting. What you change there (name, authors, thumbnail, permissions, bones) goes into the exported VRM, in 0.x and 1.0.
- The button only appears when the VRM format extension is installed. Pressing it again never overwrites your changes.

## 2.9.0

- **Open the VRM in Blender**: after exporting, opens the result in its own scene without touching your model.
- Works with the **VRM format** extension when it is installed: the opened VRM keeps its humanoid bones, expressions, physics and MToon materials editable in its panels, and a button runs its **Check VRM Model**. The extension is optional; without it the VRM opens for viewing only.

## 2.8.0

- New **Fix what can be fixed** button under **2. Check**. It corrects weights where the check found problems, tests again, and keeps only the changes that help: hair or parts tied to a loose bone, seams that open, parts that follow the wrong bone, stretched cloth. The shape of the model does not change.
- **2. Check** now counts the points that do not follow any body bone.

## 2.7.0

- **Tails**: Create skeleton finds a tail that starts at the back of the hips, separate or joined to the body, and gives it one chain with physics.
- A tail to one side no longer triggers the unusable pose warning.
- **Loose textures**: if a material arrives without an image and there is a texture with its name next to the model (`Femme_Tail_BaseColor.png` for `Tail`), it is added on open. Materials left without a texture are listed.

## 2.6.1

- A-pose models with wide clothes: the arm now turns from inside the shoulder, so a lowered arm hangs in one line instead of looking broken.

## 2.6.0

Better results when creating the skeleton of models with many layers of clothes.

- Arms: in A-pose models the shoulder no longer ends up outside the body, and a cuff or glove is not mistaken for the elbow.
- Clothes: covered skin moves with the cloth on top of it, so it does not poke through. Cuffs, sleeves and straps are no longer hidden by mistake.
- Buttons, zippers, pockets and belts follow the piece they sit on.
- Hair made of many strands shares a few bone chains, so strands no longer split apart.
- Optional eyelids use the eyelashes of the model instead of drawing new ones.

## 2.5.1

- **Create skeleton** now warns before starting if the model is too heavy or its pose cannot be used, instead of freezing Blender.

## 2.5.0

- New **Optional extras** section. Everything is off by default: the model stays as it is unless you ask.
- Optional hair physics for models with bones whose hair is fixed to the head.

## 2.4.0

- Movement test inside **2. Check**: bends the model in 8 poses and shows where it breaks.
- Thigh skin that is sewn to the legs no longer stays behind with the hips.

## 2.3.0

- Exports VRM 1.0 as well as VRM 0.x, or both at once.

## 2.2.0 - first public beta

- Interface in English and Spanish.
- Tight bands and belts no longer lose faces when the skeleton is created.
- Eyes are tested before exporting: if the iris would bend, they stay still.
- Shoulders are placed inside loose shoulder pads.
- New eyelids and mouths are only added if you ask for them.
