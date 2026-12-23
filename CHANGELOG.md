# Changelog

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
