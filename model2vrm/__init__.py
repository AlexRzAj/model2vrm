# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 ReeseTart
#
# Model2VRM: turns almost any humanoid model into a VRM avatar (0.x or 1.0), inside Blender.
# Made by ReeseTart together with Claude (AI). See README.md.
#
# Why a single file: the export runs this same file in a second, hidden Blender
# on a temporary copy, so the user's .blend is never touched.
# Comments and names in the code are in Spanish; every text the user sees is in English and Spanish.
bl_info = {
    "name": "Model2VRM",
    "author": "ReeseTart",
    "version": (2, 13, 2),
    "blender": (4, 2, 0),
    "location": "3D View > N > VRM",
    "category": "Import-Export",
    "description": "Turn any humanoid model into a VRM avatar: skeleton, weights, blink, mouth and physics",
    "doc_url": "https://github.com/AlexRzAj/model2vrm",
}
import bpy, sys, os, re, ast, unicodedata, json, struct, math, zlib, copy, subprocess, tempfile, shutil, time
import numpy as np
from bpy.props import (
    StringProperty,
    BoolProperty,
    FloatProperty,
    EnumProperty,
    PointerProperty,
    CollectionProperty,
    FloatVectorProperty,
)

MARCA = "model2vrm 2.13"

# =============================== IDIOMAS ===============================
IDIOMA = ["en"]
EN = {
    "Experimental: puede no calzar. Ctrl+Z": "Experimental: may not fit. Undo: Ctrl+Z",
    "Mueve los párpados que ya trae": "Moves the eyelids it already has",
    "Usa los ojos cerrados de su textura": "Uses the closed eyes in its texture",
    "Lo vuelve a crear": "Makes it again",
    "Solo si trae párpados propios": "Only if it has its own eyelids",
    "Mueve los labios que ya trae": "Moves the lips it already has",
    "Usa las bocas de su textura": "Uses the mouths in its texture",
    "La vuelve a crear": "Makes it again",
    "Solo si trae labios propios": "Only if it has its own lips",
    "Le crea huesos para que se mueva": "Creates bones so it can move",
    "Parpadeo: no, pero su hoja trae ojos cerrados": "Blink: no, but its face sheet has closed eyes",
    "Boca: no, pero su hoja trae bocas dibujadas": "Mouth: no, but its face sheet has mouths",
    "Crea el parpadeo moviendo los párpados que el modelo ya trae, o con los ojos cerrados de su hoja de dibujos": "Creates the blink by moving the eyelids the model already has, or with the closed eyes in its face sheet",
    "Crea vocales, alegría y tristeza moviendo los labios que el modelo ya trae, o con las bocas de su hoja de dibujos": "Creates vowels, joy and sorrow by moving the lips the model already has, or with the mouths in its face sheet",
    "Física: %d grupos en Spring Bone": "Physics: %d groups in Spring Bone",
    "Física: ya estaba en Spring Bone": "Physics: already in Spring Bone",
    "Física: este modelo no tiene": "Physics: this model has none",
    "Parpadeo: ya tiene (%s)": "Blink: already there (%s)",
    "Parpadeo: agregado (%s)": "Blink: added (%s)",
    "Parpadeo: no, pero tiene párpados para moverlos": "Blink: no, but it has eyelids to move",
    "Parpadeo: no, y no trae párpados": "Blink: no, and it has no eyelids",
    "Parpadeo: no. Pulsa Revisar para ver si tiene párpados": "Blink: no. Press Check to look for eyelids",
    "Boca: ya tiene (%s)": "Mouth: already there (%s)",
    "Boca: agregada (%s)": "Mouth: added (%s)",
    "Boca: no, pero tiene labios para moverlos": "Mouth: no, but it has lips to move",
    "Boca: es un dibujo, no se mueve": "Mouth: it is a drawing, it does not move",
    "Boca: no. Pulsa Revisar para ver si tiene labios": "Mouth: no. Press Check to look for lips",
    "Física en el pelo: ya tiene (%s cadenas)": "Hair physics: already there (%s chains)",
    "Física en el pelo: no": "Hair physics: no",
    "Exportar con los datos de VRM format": "Export with the VRM format data",
    "La ficha, los huesos y la física salen como estén en los paneles de VRM format, no como están aquí": "The model info, bones and physics are exported as they are in the VRM format panels, not as they are here",
    "Pasar datos a VRM format": "Send data to VRM format",
    "Llena los paneles de VRM format con la ficha, los huesos y la física que encontró Model2VRM, para que los cambies antes de exportar. Si lo pulsas otra vez solo completa lo que esté vacío": "Fills the VRM format panels with the info, bones and physics found by Model2VRM, so you can change them before exporting. Pressing it again only fills what is empty",
    "Esta versión de VRM format guarda sus datos de otra forma: %s": "This version of VRM format stores its data differently: %s",
    "Listo: la ficha y los huesos están en los paneles de VRM format. Lo que cambies ahí sale en el VRM": "Done: the info and bones are in the VRM format panels. What you change there goes into the VRM",
    "Abrir el VRM en Blender": "Open the VRM in Blender",
    "Abrir el VRM 1.0": "Open the VRM 1.0",
    "Volver a mi modelo": "Back to my model",
    "Revisar con VRM format": "Check with VRM format",
    "Abre el VRM exportado en una escena aparte, sin tocar tu modelo. Con la extensión VRM format instalada quedan editables los huesos, expresiones, física y materiales del VRM": "Opens the exported VRM in its own scene, without touching your model. With the VRM format extension installed, the bones, expressions, physics and materials of the VRM can be edited",
    "Regresa a la escena de tu modelo. La del VRM se queda guardada en el archivo": "Goes back to the scene of your model. The VRM scene stays in the file",
    "No encuentro el VRM. Expórtalo otra vez": "Cannot find the VRM. Export it again",
    "No se pudo abrir el VRM: %s": "Could not open the VRM: %s",
    "Ya no existe la escena de tu modelo": "The scene of your model no longer exists",
    "Este es el VRM exportado. Sus huesos, expresiones y física se editan en los paneles de VRM format": "This is the exported VRM. Edit its bones, expressions and physics in the VRM format panels",
    "Este es el VRM exportado, solo para verlo. Para editar sus datos instala la extensión VRM format": "This is the exported VRM, for viewing only. To edit its data install the VRM format extension",
    "Arreglar lo que se pueda": "Fix what can be fixed",
    "Corrige los pesos donde la revisión encontró fallas y vuelve a probar. Solo deja los cambios que mejoran. No cambia la forma del modelo. Se deshace con Ctrl+Z": "Corrects the weights where the check found problems and tests again. Keeps only the changes that help. Does not change the shape of the model. Undo with Ctrl+Z",
    "%d puntos de %s no siguen a ningún hueso del cuerpo. Pulsa Arreglar": "%d points of %s do not follow any body bone. Press Fix",
    "%d puntos sueltos ya siguen al cuerpo": "%d loose points now follow the body",
    "Arreglado: %s": "Fixed: %s",
    "Mejoró, pero revísalo: %s": "Better, but take a look: %s",
    "No pude arreglarlo solo: %s": "Could not fix on its own: %s",
    "No había nada que arreglar": "Nothing to fix",
    "Puse las texturas de: %s": "Textures added to: %s",
    "Sin textura: %s": "No texture found for: %s",
    "Es muy pesado (%d mil puntos) y Blender puede quedarse sin responder unos %d minutos. Lo que más pesa: %s. Redúcelo con el modificador Decimate": "It is very heavy (%d thousand vertices) and Blender may stop responding for about %d minutes. Heaviest parts: %s. Reduce it with the Decimate modifier",
    "Su pose no sirve para crear el esqueleto: un lado del cuerpo no se parece al otro. Tiene que estar de pie, en T o en A, con los dos pies en el suelo": "Its pose cannot be used to create the skeleton: one side of the body does not match the other. It must stand in T-pose or A-pose, with both feet on the ground",
    "Si igual quieres intentarlo, pulsa Crear esqueleto otra vez": "To try anyway, press Create skeleton again",
    "%s (%d mil)": "%s (%d thousand)",
    "Opcionales": "Optional extras",
    "Apagado = el modelo sale tal como es": "Off = the model stays as it is",
    "Parpadeo": "Blink",
    "Boca": "Mouth",
    "Ojos %d": "Eyes %d",
    "Física en el pelo": "Hair physics",
    "Si el pelo está pegado a la cabeza, le crea huesos para que se mueva": "If the hair is fixed to the head, creates bones so it can move",
    "Agregar lo marcado": "Add what is checked",
    "Agrega al modelo solo lo que marcaste arriba. Se deshace con Ctrl+Z": "Adds only what you checked above. Undo with Ctrl+Z",
    "Marca primero qué quieres agregar": "First check what you want to add",
    "Agregar física al pelo": "Add hair physics",
    "Para modelos que ya traen huesos pero no en el pelo: le crea cadenas y reparte sus pesos. El resto no cambia": "For models that have bones but none in the hair: creates chains and their weights. Nothing else changes",
    "El pelo ya trae sus propios huesos: selecciónalos en Pose Mode y pulsa Pelo": "The hair already has its own bones: select them in Pose Mode and press Hair",
    "No encontré pelo que cuelgue. Ayuda que el material se llame hair o pelo": "No hanging hair found. It helps if the material is called hair",
    "Pelo con física: %d cadenas nuevas": "Hair physics: %d new chains",
    "No pude probar el movimiento: %s": "Could not run the movement test: %s",
    "al bajar los brazos": "when the arms go down",
    "al subir los brazos": "when the arms go up",
    "al doblar los codos": "when the elbows bend",
    "al agacharse": "when crouching",
    "al girar la cabeza": "when the head turns",
    "al mover solo el lado izquierdo": "when only the left side moves",
    "al mover solo el lado derecho": "when only the right side moves",
    "al girar la cintura": "when the waist turns",
    "Hombros": "Shoulders",
    "Codos y manos": "Elbows and hands",
    "Rodillas y pies": "Knees and feet",
    "Cuello y cabeza": "Neck and head",
    "Torso": "Torso",
    "se estira": "stretches",
    "se abre una costura": "a seam opens",
    "se mueve y no debería": "moves when it should not",
    "Ver": "Show",
    "Pone al modelo en la pose donde falla y selecciona los puntos con problemas": "Puts the model in the pose where it fails and selects the problem vertices",
    "Este rig se mueve con controles: haz tú la pose para verlo": "This rig moves with controls: pose it yourself to see the problem",
    "Prueba de movimiento": "Movement test",
    "Bien": "Good",
    "Mal": "Bad",
    "Quitar la pose": "Remove the pose",
    "Formato": "Format",
    "VSeeFace solo abre VRM 0.x. Warudo y VNyan abren los dos": "VSeeFace only opens VRM 0.x. Warudo and VNyan open both",
    "Para VSeeFace y casi todos los programas": "For VSeeFace and almost every app",
    "Para Warudo, VNyan y otros programas nuevos. VSeeFace no lo abre": "For Warudo, VNyan and other newer apps. VSeeFace cannot open it",
    "Los dos": "Both",
    "Guarda dos archivos: nombre.vrm y nombre_vrm1.vrm": "Saves two files: name.vrm and name_vrm1.vrm",
    "nada": "nothing",
    "Hay pesos en huesos que no deforman, los ignoro: ": "Some weights are on non-deforming bones, ignoring them: ",
    "Los nombres de los huesos no dicen qué son: los reconocí por su posición. Revisa la lista": "The bone names say nothing useful, so I matched them by position. Check the list",
    'Expresión %s: no existe la shape key o cara "%s"': 'Expression %s: there is no shape key or face called "%s"',
    'Material "%s": usa varias imágenes, exporto solo %s': 'Material "%s" uses several images, exporting only %s',
    'Material "%s": la textura usa coordenadas que no viajan': 'Material "%s": the texture uses coordinates that VRM cannot store',
    'Material "%s": el nodo Mapping gira o usa algo que no viaja': 'Material "%s": the Mapping node rotates or uses something VRM cannot store',
    'Material "%s": la textura pasa por un nodo %s que no viaja': 'Material "%s": the texture goes through a %s node that VRM cannot store',
    'Material "%s": los nodos de color no viajan (%s). Si se ve distinto, hornéalo a una imagen': 'Material "%s": color nodes are not exported (%s). If it looks different, bake it to an image',
    "La imagen %s usa UDIM: solo viaja el primer cuadro": "Image %s uses UDIM: only the first tile is exported",
    'No encuentro la imagen "%s". Ruta: %s': 'Image "%s" not found. Path: %s',
    "La imagen %s es HDR/EXR: la convierto a 8 bits": "Image %s is HDR/EXR: converting it to 8 bits",
    '"%s": %s no viaja': '"%s": %s is not exported',
    '"%s": tenía activas %d shape keys (%s), la exporto con todas en 0': '"%s" had %d active shape keys (%s), exporting it with all of them at 0',
    '"%s": un modificador cambia el número de puntos con la shape key %s, la salto': '"%s": a modifier changes the vertex count with shape key %s, skipping it',
    'No hay ninguna malla unida a "%s" (con modificador Armature, o hija de un hueso)': 'No mesh is attached to "%s" (with an Armature modifier, or parented to a bone)',
    "Faltan huesos por asignar: ": "These bones still need to be assigned: ",
    'El orden de los huesos hace un círculo en "%s": revisa la lista de huesos': 'The bone order loops at "%s": check the bone list',
    "Los dos brazos están en el mismo lugar": "Both arms are in the same place",
    "El personaje no mira al frente (-Y): lo giro solo": "The character does not face forward (-Y): rotating it automatically",
    '"%s" no tiene caras, la salto': '"%s" has no faces, skipping it',
    '"%s" cuelga del hueso "%s" que no viaja: lo pego al más cercano': '"%s" is parented to bone "%s", which is not exported: attaching it to the closest one',
    '"%s" cuelga del Armature pero sin pesos ni hueso: lo pego a %s': '"%s" is parented to the Armature without weights or a bone: attaching it to %s',
    "%d puntos sin peso: los pego al hueso más cercano": "%d vertices without weights: attaching them to the closest bone",
    "El personaje mide %.2f m: si se ve gigante o diminuto, pon una Altura final": "The character is %.2f m tall: if it looks huge or tiny, set a Final height",
    "No pude leer la miniatura": "Could not read the thumbnail",
    "No pude sacar la foto (%s). El VRM sale igual, sin miniatura": "Could not take the picture (%s). The VRM still works, without a thumbnail",
    "Esas caras no tienen una textura": "Those faces have no texture",
    "La textura está dentro de un grupo de nodos: sácala del grupo": "The texture is inside a node group: take it out of the group",
    "Qué dibujo de la hoja se ve": "Which drawing of the sheet is shown",
    'No encuentro la textura "%s" junto al .dae': 'Texture "%s" not found next to the .dae',
    "El material %s apuntaba a %s, pero por su nombre le toca %s: uso esa": "Material %s pointed to %s, but its name matches %s: using that one",
    "El .dae no tiene escena": "The .dae has no scene",
    '"%s": tipo de deformación no soportado': '"%s": unsupported deformation type',
    '"%s": usa %s, esa parte no la leo': '"%s" uses %s, that part is not read',
    "El .dae no trae mallas que pueda leer": "The .dae has no readable meshes",
    "El modelo medía %.1f m: lo escalé a %.2f m": "The model was %.1f m tall: scaled it to %.2f m",
    "No encuentro los brazos. Ayuda que estén separados del cuerpo, en T o en A": "Arms not found. It helps if they are away from the body, in T-pose or A-pose",
    "No distingo las dos piernas (¿falda?): puse la cadera por proporción, revísala": "Could not tell the two legs apart (skirt?): placed the hips by proportion, please check them",
    "No estoy seguro de que mire al frente (vista Front de Blender)": "Not sure the model faces forward (Blender's Front view)",
    "Los ojos no están hechos para girar: los dejo fijos": "These eyes are not made to rotate: keeping them still",
    "El modelo medía %.2f m: lo escalé a 1.50 m": "The model was %.2f m tall: scaled it to 1.50 m",
    "No miraba al frente: lo giré %d grados": "It was not facing forward: rotated it %d degrees",
    "Ojo izq": "Left eye",
    "Ojo der": "Right eye",
    "Boca %d": "Mouth %d",
    "ojos con sus propios dibujos": "eyes using their own drawings",
    "boca con sus propios dibujos": "mouth using its own drawings",
    "No encuentro la cabeza: revisa la lista de huesos": "Head not found: check the bone list",
    "Ninguna malla sigue a la cabeza: faltan pesos": "No mesh follows the head: weights are missing",
    "No veo la cara de frente": "Could not see the face from the front",
    'Este modelo no trae párpados propios: no le inventé ninguno. Si quieres probar, marca "Poner párpados nuevos encima"': 'This model has no eyelids of its own, so none were added. To try it, check "Put new eyelids on top"',
    "parpadeo ": "blink ",
    "moviendo sus párpados": "moving its own eyelids",
    "con párpados nuevos": "with new eyelids",
    "No encontré los ojos, así que no hay parpadeo": "Eyes not found, so there is no blink",
    "boca moviendo sus labios": "mouth moving its own lips",
    'La boca de este modelo es solo un dibujo: no le inventé otra. Si quieres probar, marca "Poner una boca nueva encima"': 'This model\'s mouth is only painted, so no new one was added. To try it, check "Put a new mouth on top"',
    "No vi una boca pintada: puse una donde suele ir, revísala": "No painted mouth found: placed one where it usually goes, please check it",
    "boca nueva encima de la pintada": "new mouth over the painted one",
    "Escribe - para no usar ninguno": "Type - to use none",
    "Puedes sumar varias:  sonrisa + ojos_felices.  Escribe - para no usar ninguna": "You can add several:  smile + happy_eyes.  Type - to use none",
    "Hueso": "Bone",
    "Huesos": "Bones",
    "Mostrar dedos": "Show fingers",
    "Expresiones": "Expressions",
    "Físicas": "Physics",
    "Aspecto y tamaño": "Look and size",
    "Ficha del modelo": "Model info",
    "Poner en T": "Set to T-pose",
    "VRM necesita al personaje en T. Tu archivo no cambia": "VRM needs the character in T-pose. Your file is not changed",
    "Enderezar huesos de piernas": "Straighten leg bones",
    "Evita que las piernas se junten en VSeeFace. La forma del modelo no cambia": "Keeps the legs from closing in VSeeFace. The model's shape does not change",
    "Subir brazos (grados)": "Raise arms (degrees)",
    "Aleja los brazos del cuerpo. Útil con ropa ancha (prueba 5 a 8)": "Moves the arms away from the body. Useful with wide clothes (try 5 to 8)",
    "Altura final (m)": "Final height (m)",
    "0 = dejarla como está": "0 = leave as is",
    "Usar valores actuales de shape keys": "Use current shape key values",
    "Actívalo si usas shape keys para dar forma al cuerpo": "Turn it on if you use shape keys to shape the body",
    "Estilo": "Style",
    "Sombra dura": "Hard shadow",
    "Plano": "Flat",
    "Sin sombra": "No shadow",
    "Sombra": "Shadow",
    "Contorno (mm)": "Outline (mm)",
    "Color contorno": "Outline color",
    "Saturación": "Saturation",
    "Contraste": "Contrast",
    "Textura máxima": "Max texture size",
    "Poner párpados nuevos encima": "Put new eyelids on top",
    "Para ojos pintados o sin párpado propio: pone unos nuevos encima. Puede no calzar con todos los modelos, revísalo": "For painted eyes or eyes without lids: puts new ones on top. It may not fit every model, check the result",
    "Poner una boca nueva encima": "Put a new mouth on top",
    "Para bocas pintadas: borra la línea y pone una nueva encima. Puede no calzar con todos los modelos, revísala": "For painted mouths: erases the line and puts a new one on top. It may not fit every model, check the result",
    "Con física en pelo, falda y listones": "Physics for hair, skirt and ribbons",
    "Al crear el esqueleto, pone cadenas de huesos a las coletas largas, corbatas y faldas que sean piezas sueltas": "When creating the skeleton, adds bone chains to long ponytails, ties and skirts that are separate pieces",
    "Detectar por nombre": "Detect by name",
    "pelo, falda, cola, cadena... (también en inglés)": "hair, skirt, tail, chain... (also in Spanish)",
    "Colisiones con el cuerpo": "Collide with the body",
    "Sacar foto automática": "Automatic thumbnail",
    "Si no eliges una miniatura, le toma un retrato al exportar": "If you do not choose a thumbnail, it takes a portrait when exporting",
    "Lo hice yo": "I made it",
    "Pone tu nombre como autor. Se recuerda para la próxima": "Puts your name as the author. It is remembered for next time",
    "Versión": "Version",
    "Nombre": "Name",
    "Autor": "Author",
    "Contacto": "Contact",
    "Miniatura": "Thumbnail",
    "Quién lo usa": "Who can use it",
    "Solo yo": "Only me",
    "Quien yo autorice": "People I authorize",
    "Todos": "Everyone",
    "Uso comercial": "Commercial use",
    "Sí": "Yes",
    "No hay ningún Armature en la escena": "There is no Armature in the scene",
    'No hay mallas unidas a "%s". Únelas con Ctrl+P > With Automatic Weights': 'No meshes are attached to "%s". Attach them with Ctrl+P > With Automatic Weights',
    "Detectar": "Detect",
    "Busca el Armature, los huesos y las expresiones": "Finds the Armature, the bones and the expressions",
    "Faltan: ": "Missing: ",
    "%s: %d mallas, %d huesos reconocidos": "%s: %d meshes, %d bones recognized",
    "Revisar": "Check",
    "Dice qué va a salir, dobla el modelo en 8 poses y avisa dónde se rompe. No exporta nada": "Shows what will be exported, bends the model in 8 poses and tells you where it breaks. Nothing is exported",
    "No encuentro la imagen ": "Image not found: ",
    "Mallas (%d): %s": "Meshes (%d): %s",
    "Huesos humanos: %d": "Humanoid bones: %d",
    "Expresiones: %d": "Expressions: %d",
    "Físicas: ": "Physics: ",
    "ninguna": "none",
    "! FALTAN: ": "! MISSING: ",
    "! No hay parpadeo: necesita una shape key": "! No blink: it needs a shape key",
    "! No hay boca A: necesita una shape key": '! No "A" mouth: it needs a shape key',
    "Marcar física": "Mark physics",
    "Marca los huesos seleccionados y todos sus hijos": "Marks the selected bones and all their children",
    "Entra a Pose Mode y selecciona el primer hueso de la cadena": "Enter Pose Mode and select the first bone of the chain",
    "%d huesos: %s": "%d bones: %s",
    "sin física": "no physics",
    "Pose a expresión": "Pose to expression",
    "Convierte la pose actual (por ejemplo de la cara) en una shape key": "Turns the current pose (of the face, for example) into a shape key",
    "joy, angry, sorrow, blink, A, I, U, E, O... o el que quieras": "joy, angry, sorrow, blink, A, I, U, E, O... or any name you like",
    "La pose no mueve ninguna malla": "The pose does not move any mesh",
    '"%s" guardada en %d mallas. Ahora regresa los huesos a su lugar (Alt+G, Alt+R, Alt+S) y pulsa Detectar': '"%s" saved in %d meshes. Now reset the bones (Alt+G, Alt+R, Alt+S) and press Detect',
    "Hoja de caras": "Face sheet",
    "Para texturas con muchas caras pintadas: en Edit Mode selecciona las caras (polígonos) de los ojos o la boca y dime cada cuántos píxeles está el siguiente dibujo": "For textures with many painted faces: in Edit Mode select the eye or mouth polygons and enter how many pixels away the next drawing is",
    "Paso a la derecha (px)": "Step to the right (px)",
    "Paso hacia abajo (px)": "Step down (px)",
    "Dibujos por fila": "Drawings per row",
    "Dibujos en total": "Total drawings",
    "Entra a Edit Mode y selecciona los polígonos de la cara": "Enter Edit Mode and select the face polygons",
    "No hay polígonos seleccionados": "No polygons selected",
    'Listo: "%s 1" a "%s %d" ya se pueden usar en Expresiones': 'Done: "%s 1" to "%s %d" can now be used in Expressions',
    'No encuentro la textura "%s": ponla junto al modelo': 'Texture "%s" not found: put it next to the model',
    "Abrir modelo": "Open model",
    "Abre .dae, .obj, .fbx o .glb. Si viene en varios archivos, selecciónalos todos juntos": "Opens .dae, .obj, .fbx or .glb. If it comes in several files, select them all together",
    "Altura (m), 0 = automática": "Height (m), 0 = automatic",
    "No conozco archivos .": "Unknown file type .",
    "No pude abrirlo: %s": "Could not open it: %s",
    "El modelo mide %.1f m: el VRM saldrá de 1.50 m (cámbialo en Altura final)": "The model is %.1f m tall: the VRM will be 1.50 m (change it in Final height)",
    "%d mallas%s": "%d meshes%s",
    ", %d huesos": ", %d bones",
    ". No trae huesos: pulsa Crear esqueleto": ". No bones: press Create skeleton",
    "Crear esqueleto": "Create skeleton",
    "Para modelos sin huesos: de pie, mirando al frente y con los brazos abiertos": "For models without bones: standing, facing forward, with the arms open",
    "No hay mallas sin esqueleto a la vista": "There are no visible meshes without a skeleton",
    "Esqueleto creado. Míralo en Edit Mode: si un hueso está mal, muévelo (X Mirror prendido) y pulsa Recalcular pesos": "Skeleton created. Look at it in Edit Mode: if a bone is off, move it (with X Mirror on) and press Recalculate weights",
    "Crear parpadeo y boca": "Create blink and mouth",
    "Crea parpadeo, vocales, alegría y tristeza. Mueve los párpados y la boca que el modelo ya trae; si no trae, no inventa nada a menos que prendas las casillas de abajo": "Creates blink, vowels, joy and sorrow. Moves the eyelids and mouth the model already has; if it has none, nothing is added unless you turn on the options below",
    "Pulsa Detectar primero": "Press Detect first",
    "Cara: ": "Face: ",
    "Recalcular pesos": "Recalculate weights",
    "Vuelve a repartir los pesos de todas las mallas de este esqueleto. BORRA los pesos anteriores": "Redoes the weights of every mesh on this skeleton. DELETES the previous weights",
    "Elige primero el Armature": "Choose the Armature first",
    "Pesos listos": "Weights done",
    "Modelo para VRM (.dae .obj .fbx .glb)": "Model for VRM (.dae .obj .fbx .glb)",
    "Pintaste dentro de Blender y no guardaste la imagen: ": "You painted inside Blender and did not save the image: ",
    "Algo falló. Mira Window > Toggle System Console. ": "Something failed. See Window > Toggle System Console. ",
    "Exportar VRM": "Export VRM",
    "LISTO: ": "DONE: ",
    "VRM listo: ": "VRM ready: ",
    "1. Detectar": "1. Detect",
    "2. Revisar": "2. Check",
    "3. Exportar VRM": "3. Export VRM",
    "El modelo trae una sola boca abierta (%s): las demás vocales usan esa, abriendo menos": "The model has a single open mouth (%s): the other vowels use it too, opening less",
    "Las demás shape keys salen con su nombre": "Other shape keys keep their own name",
    "Marcar huesos seleccionados (Pose Mode):": "Mark selected bones (Pose Mode):",
    "Sin física": "No physics",
    "Pelo": "Hair",
    "Ropa / falda": "Clothes / skirt",
    "Cola / orejas": "Tail / ears",
    "Cuerda / cadena": "Rope / chain",
    "Cuerpo suave": "Soft body",
    "Corbata / firme": "Tie / stiff",
    "Falda con vuelo": "Flared skirt",
    "Capa larga": "Long cape",
    "Cadera": "Hips",
    "Columna": "Spine",
    "Pecho": "Chest",
    "Pecho alto": "Upper chest",
    "Cuello": "Neck",
    "Cabeza": "Head",
    "Mandíbula": "Jaw",
    "Ojo": "Eye",
    "Hombro": "Shoulder",
    "Brazo": "Upper arm",
    "Antebrazo": "Lower arm",
    "Mano": "Hand",
    "Muslo": "Upper leg",
    "Pierna": "Lower leg",
    "Pie": "Foot",
    "Punta del pie": "Toes",
    "Pulgar": "Thumb",
    "Índice": "Index",
    "Medio": "Middle",
    "Anular": "Ring",
    "Meñique": "Little",
    " izq": " L",
    " der": " R",
    "%.1f MB, %d huesos, %d triángulos, %d expresiones, %d físicas": "%.1f MB, %d bones, %d triangles, %d expressions, %d physics bones",
}


def traduce(t):
    return EN.get(t, t) if IDIOMA[0] == "en" else t


class Aviso(Exception):
    pass


AVISOS = []


def avisar(t):
    if t not in AVISOS:
        AVISOS.append(t)
        print("AVISO:", t)


# =============================== NOMBRES DE HUESOS ===============================
CENTRO = ["hips", "spine", "chest", "upperChest", "neck", "head", "jaw"]
LADO = ["Eye", "Shoulder", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot", "Toes"]
DEDOS = ["Thumb", "Index", "Middle", "Ring", "Little"]
FAL = ["Proximal", "Intermediate", "Distal"]
OBLIG = ["hips", "spine", "chest", "neck", "head"] + [
    s + p for s in ("left", "right") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")
]
TODOS = (
    CENTRO + [s + p for s in ("left", "right") for p in LADO] + [s + d + f for s in ("left", "right") for d in DEDOS for f in FAL]
)
ES = {
    "hips": "Cadera",
    "spine": "Columna",
    "chest": "Pecho",
    "upperChest": "Pecho alto",
    "neck": "Cuello",
    "head": "Cabeza",
    "jaw": "Mandíbula",
    "Eye": "Ojo",
    "Shoulder": "Hombro",
    "UpperArm": "Brazo",
    "LowerArm": "Antebrazo",
    "Hand": "Mano",
    "UpperLeg": "Muslo",
    "LowerLeg": "Pierna",
    "Foot": "Pie",
    "Toes": "Punta del pie",
    "Thumb": "Pulgar",
    "Index": "Índice",
    "Middle": "Medio",
    "Ring": "Anular",
    "Little": "Meñique",
}


def bonito(h):
    if h in ES:
        return traduce(ES[h])
    s = traduce(" izq") if h.startswith("left") else traduce(" der")
    r = h[4:] if h.startswith("left") else h[5:]
    if r in ES:
        return traduce(ES[r]) + s
    for d in DEDOS:
        if r.startswith(d):
            return "%s %d%s" % (traduce(ES[d]), FAL.index(r[len(d) :]) + 1, s)


ALIAS = {
    "hips": "hips hip pelvis cadera caderas cog",
    "spine": "spine spine01 abdomen waist columna cintura torso lowerbody",
    "chest": "chest spine1 spine02 ribs pecho torax upperbody",
    "upperChest": "upperchest spine2 spine3 spine03 pechoalto upperbody2",
    "neck": "neck neck01 cuello",
    "head": "head cabeza",
    "jaw": "jaw mandibula jawmaster",
    "Eye": "eye ojo faceeye eyeball",
    "Shoulder": "shoulder clavicle collar collarbone hombro clavicula",
    "UpperArm": "upperarm arm uparm shldr brazo armupper bicep",
    "LowerArm": "lowerarm forearm elbow antebrazo codo armlower foreArm",
    "Hand": "hand wrist mano muneca",
    "UpperLeg": "upperleg thigh upleg muslo legupper",
    "LowerLeg": "lowerleg shin calf knee pierna leglower rodilla espinilla",
    "Foot": "foot ankle pie tobillo",
    "Toes": "toes toe toebase ball punta dedos",
}
AL = {a.lower(): h for h, s in ALIAS.items() for a in s.split()}
DED = {
    "thumb": "Thumb",
    "pulgar": "Thumb",
    "index": "Index",
    "indice": "Index",
    "middle": "Middle",
    "mid": "Middle",
    "medio": "Middle",
    "ring": "Ring",
    "anular": "Ring",
    "pinky": "Little",
    "little": "Little",
    "menique": "Little",
}


def pelar(n):
    """nombre de hueso -> (lado, base en minusculas sin simbolos, tiene sufijo .001)"""
    n = re.sub(r"^(.*:)", "", n)
    n = re.sub(r"^(DEF|ORG)[-_]", "", n)
    n = re.sub(r"^J_(Bip|Sec|Adj)_", "", n)
    n = re.sub(r"^(Bip\d*|ValveBiped\.Bip\d*|CC_Base)[ _.]?", "", n, flags=re.I)
    dup = re.search(r"\.(\d{3})$", n)
    m = n[: dup.start()] if dup else n
    lado = ""
    for pat, k in (
        (r"[._\- ](l|left|izq|izquierd[ao])$", "left"),
        (r"[._\- ](r|right|der|derech[ao])$", "right"),
        (r"^(l|left|izq)[._\- ]", "left"),
        (r"^(r|right|der)[._\- ]", "right"),
    ):
        q = re.search(pat, m, re.I)
        if q:
            lado = k
            m = m[: q.start()] + m[q.end() :]
            break
    else:
        for pat, k in (
            (r"^left", "left"),
            (r"^right", "right"),
            (r"(?<=[a-z0-9])Left$", "left"),
            (r"(?<=[a-z0-9])Right$", "right"),
            (r"^L(?=[A-Z])", "left"),
            (r"^R(?=[A-Z])", "right"),
            (r"(?<=[a-z0-9])L$", "left"),
            (r"(?<=[a-z0-9])R$", "right"),
        ):
            q = re.search(pat, m) or (re.search(pat, m, re.I) if "eft" in pat[:6] or "ight" in pat[:7] else None)
            if q:
                lado = k
                m = m[: q.start()] + m[q.end() :]
                break
    m = re.sub(r"^C[_.]", "", m)
    return lado, re.sub(r"[^a-z0-9]", "", m.lower()), bool(dup)


def detectar(nombres, padre):
    """nombres: lista de huesos utiles (padres antes que hijos); padre: dict. Devuelve {hueso humano: nombre}"""
    P = {n: pelar(n) for n in nombres}
    H = {}

    def poner(h, n):
        if h not in H and n not in H.values():
            H[h] = n

    orden = sorted(nombres, key=lambda n: (P[n][2], not n.startswith("DEF"), nombres.index(n)))
    for n in orden:
        l, b, d = P[n]
        if d and l:
            continue
        if l:
            q = re.match(
                r"^(?:hand|f|finger|dedo)?(%s)(?:finger)?0?([0-3]|proximal|intermediate|distal|metacarpal)?$" % "|".join(DED), b
            )
            if q:
                f = q.group(2) or "1"
                f = {"proximal": "1", "intermediate": "2", "distal": "3", "metacarpal": "0"}.get(f, f)
                if f != "0":
                    poner(l + DED[q.group(1)] + FAL[int(f) - 1], n)
                elif q.group(1) in ("thumb", "pulgar"):
                    H.setdefault("_t0" + l, n)
                continue
            h = AL.get(b) or (AL.get(re.sub(r"\d$", "", b)) if re.match(r"^toe\d$", b) else None)
            if h in LADO:
                poner(l + h, n)
            elif b == "leg":
                H.setdefault("_leg" + l, n)
        elif b in AL and AL[b] in CENTRO and not re.match(r"^spine\d*$", b):
            poner(AL[b], n)
    for l in ("left", "right"):
        leg = H.pop("_leg" + l, None)
        if leg:
            poner(l + ("LowerLeg" if l + "UpperLeg" in H else "UpperLeg"), leg)
        t = H.pop("_t0" + l, None)  # pulgares que empiezan en 0 (Thumb0, 1, 2)
        if t and l + "ThumbDistal" not in H:
            c = [t, H.get(l + "ThumbProximal"), H.get(l + "ThumbIntermediate")]
            for f, n in zip(FAL, c):
                if n:
                    H[l + "Thumb" + f] = n

    # --- la columna se lee por como esta conectada, no por el numero
    def sube(n):
        r = []
        while n and n not in r:
            r.append(n)
            n = padre.get(n)
        return r[::-1]

    cab = H.get("head")
    hom = [H.get(l + k) for l in ("left", "right") for k in ("Shoulder", "UpperArm") if H.get(l + k)]
    pier = [H.get(l + "UpperLeg") for l in ("left", "right") if H.get(l + "UpperLeg")]
    esp = [n for n in nombres if not P[n][0] and re.match(r"^(spine|columna)\d*$", re.sub(r"\.\d+$", "", P[n][1]))]
    if not cab and esp:
        cab = max(esp, key=lambda n: len(sube(n)))
        H["head"] = cab
    if cab:
        ch = sube(cab)
        rama = next((x for h in hom for x in sube(h)[::-1] if x in ch and x != h), None)
        cad = H.get("hips") if H.get("hips") in ch else None
        if not cad and pier:
            cad = next((x for x in sube(pier[0])[::-1] if x in ch and x != pier[0]), None)
        if not cad and esp:
            cad = next((x for x in ch if x in esp), None)
        if cad and rama and ch.index(rama) >= ch.index(cad):
            for k in ("spine", "chest", "upperChest", "neck"):
                H.pop(k, None)
            fin_ = ch.index(rama) + 1  # Biped de 3ds Max: las claviculas cuelgan del cuello, y el cuello no es el pecho
            while fin_ - 1 > ch.index(cad) + 1 and AL.get(re.sub(r"\d+$", "", P[ch[fin_ - 1]][1])) == "neck":
                fin_ -= 1
            H["hips"] = cad
            m = [x for x in ch[ch.index(cad) + 1 : fin_]]
            if len(m) == 1:
                H["spine"] = m[0]
            elif len(m) == 2:
                H["spine"], H["chest"] = m
            elif len(m) > 2:
                H["spine"], H["chest"], H["upperChest"] = m[0], m[-2], m[-1]
            c = ch[fin_:-1]
            if c:
                H["neck"] = c[0]
    return {
        h: n for h, n in H.items() if h in TODOS and h != "jaw"
    }  # la mandibula, solo si la eliges a mano: suele dar problemas


def por_forma(nombres, padre, pos, frente=1):
    """cuando los nombres no dicen nada (joint1, Bone.003): reconoce los huesos por donde estan. frente=1 si mira a -Y"""
    hij = {n: [] for n in nombres}
    for n in nombres:
        if padre[n] in hij:
            hij[padre[n]].append(n)

    def sube(n):
        q = []
        while n:
            q.append(n)
            n = padre[n]
        return q

    def baja(n):
        return [n] + [x for c in hij[n] for x in baja(c)]

    prof = {n: len(sube(n)) for n in nombres}
    X = np.array([pos[n] for n in nombres])
    alto = np.ptp(X[:, 2])
    if len(nombres) < 12 or alto < 1e-9:
        return {}
    mid = (X[:, 0].min() + X[:, 0].max()) / 2
    tol = 0.02 * alto
    lx = lambda n: (pos[n][0] - mid) * frente

    def union(a, b):
        B = set(sube(b))
        return next((x for x in sube(a) if x in B), None)

    def tramo(a, b):
        q = []
        while b and b != a:
            q.append(b)
            b = padre[b]
        return q[::-1]

    H = {}
    hu = {}
    L = [[n for n in nombres if s * lx(n) > tol] for s in (1, -1)]
    if not L[0] or not L[1]:
        return {}
    a, b = (min(q, key=lambda n: (round(pos[n][2] / tol), prof[n])) for q in L)
    cad = union(a, b)
    if not cad:
        return {}
    pier = [tramo(cad, a), tramo(cad, b)]
    if min(map(len, pier)) < 3:
        return {}
    usados = set(baja(pier[0][0])) | set(baja(pier[1][0]))
    L = [[n for n in q if n not in usados] for q in L]
    if not L[0] or not L[1]:
        return {}
    a, b = (max(q, key=lambda n: (round(abs(lx(n)) / tol), pos[n][2])) for q in L)

    # la mano puede no ser lo mas ancho si los brazos cuelgan: se sigue la cadena hasta el final
    def fondo(n):
        while len(hij[n]) == 1:
            n = hij[n][0]
        return n

    a, b = fondo(a), fondo(b)
    pec = union(a, b)
    if not pec:
        return {}
    braz = [tramo(pec, a), tramo(pec, b)]
    for q in braz:
        for i, n in enumerate(q):
            if i >= 2 and len(hij[n]) >= 2:
                del q[i + 1 :]
                break
    if min(map(len, braz)) < 3:
        return {}
    for s, p_, z in zip(("left", "right"), pier, braz):
        for k, n in zip(("UpperLeg", "LowerLeg", "Foot", "Toes"), p_):
            H[s + k] = n
        if len(z) >= 4 and abs(lx(z[0])) < 0.5 * abs(lx(z[1])):
            H[s + "Shoulder"] = z[0]
            z = z[1:]
        for k, n in zip(("UpperArm", "LowerArm", "Hand"), z):
            H[s + k] = n
    usados |= set(baja(braz[0][0])) | set(baja(braz[1][0]))
    C = [n for n in baja(pec) if n not in usados and n not in (pec, cad) and abs(lx(n)) < 3 * tol and pos[n][2] > pos[pec][2]]
    if not C:
        return {}
    t = tramo(pec, max(C, key=lambda n: (round(pos[n][2] / tol), -prof[n])))
    if len(t) == 1:
        H["head"] = t[0]
    else:
        H["neck"], H["head"] = t[0], t[1]
    H["hips"] = cad
    if pec != cad:
        if cad in sube(pec):
            m = tramo(cad, pec)
            H["spine"] = m[0]
            if len(m) == 2:
                H["chest"] = m[1]
            elif len(m) > 2:
                H["chest"], H["upperChest"] = m[-2:]
        else:
            H["spine"] = pec  # el torso es el padre de la cadera
    return H


# =============================== ESQUELETO LIMPIO ===============================
PADRE_H = {
    "spine": ["hips"],
    "chest": ["spine"],
    "upperChest": ["chest"],
    "neck": ["upperChest", "chest"],
    "head": ["neck"],
    "jaw": ["head"],
}
for _s in ("left", "right"):
    PADRE_H.update(
        {
            _s + "Eye": ["head"],
            _s + "Shoulder": ["upperChest", "chest"],
            _s + "UpperArm": [_s + "Shoulder", "upperChest", "chest"],
            _s + "LowerArm": [_s + "UpperArm"],
            _s + "Hand": [_s + "LowerArm"],
            _s + "UpperLeg": ["hips"],
            _s + "LowerLeg": [_s + "UpperLeg"],
            _s + "Foot": [_s + "LowerLeg"],
            _s + "Toes": [_s + "Foot"],
        }
    )
    for _d in DEDOS:
        for _i, _f in enumerate(FAL):
            PADRE_H[_s + _d + _f] = [_s + _d + FAL[_i - 1]] if _i else [_s + "Hand"]


def mallas_de(arm):
    """[(objeto, 'pesos' | nombre de hueso | None)] de todo lo que cuelga de este Armature"""
    R = []
    vis = set(bpy.context.view_layer.objects)
    for o in bpy.context.scene.objects:
        if (
            o.type not in ("MESH", "CURVE", "SURFACE", "FONT", "META")
            or o.hide_render
            or o.name.startswith("WGT-")
            or o not in vis
        ):
            continue
        if any(c.hide_render for c in o.users_collection) and not any(not c.hide_render for c in o.users_collection):
            continue
        if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == arm and m.show_render for m in o.modifiers):
            R.append((o, "pesos"))
            continue
        if o.type == "MESH" and o.parent == arm and o.parent_type == "ARMATURE":
            R.append((o, "pesos"))
            continue
        x = o
        while x.parent and x.parent != arm:
            x = x.parent
        if x.parent == arm and x.parent_type == "BONE" and x.parent_bone:
            R.append((o, x.parent_bone))
        elif x.parent == arm:
            R.append((o, None))
    return R


def grupos_usados(L):
    U = set()
    for o, k in L:
        if k == "pesos":
            g = [v.name for v in o.vertex_groups]
            s = {x.group for v in o.data.vertices for x in v.groups if x.weight > 1e-4}
            U |= {g[i] for i in s if i < len(g)}
            for m in o.modifiers:  # Mirror tambien usa el lado contrario
                if m.type == "MIRROR" and m.use_mirror_vertex_groups:
                    U |= {bpy.utils.flip_name(g[i]) for i in s if i < len(g)}
        elif k:
            U.add(k)
    return U


def limpiar_padres(arm, utiles):
    B = arm.data.bones
    dentro = set(utiles)
    r = {}

    def igual(n):  # ORG-brazo -> DEF-brazo (el ultimo tramo no hace falta)
        q = re.sub(r"^(ORG|MCH)-", "", n)
        return next((c for c in ("DEF-" + q, q) if c in dentro), None)

    def busca(b, yo):
        p = b
        while p:
            for c in (p.name if p.name in dentro else None, igual(p.name)):
                if c and c != yo:
                    return c
            p = p.parent

    for n in utiles:
        r[n] = busca(B[n].parent, n)

    def debajo(x, n):  # x cuelga de n?
        k = 0
        while x and k < 999:
            if x == n:
                return True
            x = r.get(x)
            k += 1
        return False

    for n in utiles:
        q = r[n]
        if not q:
            for c in arm.pose.bones[n].constraints:
                t = getattr(c, "subtarget", "")
                if getattr(c, "target", None) == arm and t in B and t != n:
                    q = busca(B[t].parent, n)
                    if q and debajo(q, n):
                        q = None
                    if q:
                        break
        r[n] = q
    for n in utiles:  # cortar ciclos
        v = [n]
        while r[v[-1]]:
            if r[v[-1]] in v:
                r[v[-1]] = None
                break
            v.append(r[v[-1]])
    return r


def esqueleto(arm, L, manual, fis):
    B = arm.data.bones
    usados = {n for n in grupos_usados(L) if n in B}
    defo = {n for n in usados if B[n].use_deform or any(k == n for _, k in L)}
    fuera = sorted(n for n in usados - defo)
    if fuera:
        avisar(
            traduce("Hay pesos en huesos que no deforman, los ignoro: ")
            + ", ".join(fuera[:5])
            + (" ..." if len(fuera) > 5 else "")
        )
    marcados = {n for n in fis if n in B}
    hayDEF = sum(n.startswith("DEF-") for n in B.keys()) > 10
    cand = [
        b.name
        for b in B
        if (b.use_deform and (not hayDEF or b.name.startswith("DEF-")))
        or b.name in defo
        or b.name in marcados
        or b.name in manual.values()
    ]
    pad = limpiar_padres(arm, cand)
    prof = lambda n: 0 if not pad[n] else 1 + prof(pad[n])
    cand.sort(key=prof)
    H = detectar(cand, pad)
    if faltan(H):
        M = np.array(arm.matrix_world)
        pos = {n: (M @ np.array([*B[n].head_local, 1]))[:3] for n in cand}
        V = []
        for o, _ in L:
            if o.type == "MESH" and len(o.data.vertices):
                v = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", v)
                W = np.array(o.matrix_world)
                V.append(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3])
        fr = 1
        if V:
            V = np.concatenate(V)
            z0 = V[:, 2].min()
            pie = V[V[:, 2] < z0 + 0.06 * np.ptp(V[:, 2])]
            bajo = [p_ for p_ in pos.values() if p_[2] < z0 + 0.2 * np.ptp(V[:, 2])]
            if bajo and (pie[:, 1].min() + pie[:, 1].max()) / 2 > np.mean([q[1] for q in bajo]):
                fr = -1
        H2 = por_forma(cand, pad, pos, fr)
        if H2 and not faltan(H2):
            H = H2
            avisar(traduce("Los nombres de los huesos no dicen qué son: los reconocí por su posición. Revisa la lista"))
    for h, n in manual.items():
        if n == "-":
            H.pop(h, None)
        elif n in B:
            for k in [k for k, v in H.items() if v == n]:
                H.pop(k)
            H[h] = n
    for h in [h for h, n in H.items() if n not in B]:
        H.pop(h)
    return H, cand, pad, defo | marcados


def faltan(H):
    return [h for h in OBLIG if h not in H and h not in ("chest", "neck", "spine")]


# =============================== EXPRESIONES ===============================
ARKIT = "BrowDownLeft BrowDownRight BrowInnerUp BrowOuterUpLeft BrowOuterUpRight CheekPuff CheekSquintLeft CheekSquintRight EyeBlinkLeft EyeBlinkRight EyeLookDownLeft EyeLookDownRight EyeLookInLeft EyeLookInRight EyeLookOutLeft EyeLookOutRight EyeLookUpLeft EyeLookUpRight EyeSquintLeft EyeSquintRight EyeWideLeft EyeWideRight JawForward JawLeft JawOpen JawRight MouthClose MouthDimpleLeft MouthDimpleRight MouthFrownLeft MouthFrownRight MouthFunnel MouthLeft MouthLowerDownLeft MouthLowerDownRight MouthPressLeft MouthPressRight MouthPucker MouthRight MouthRollLower MouthRollUpper MouthShrugLower MouthShrugUpper MouthSmileLeft MouthSmileRight MouthStretchLeft MouthStretchRight MouthUpperUpLeft MouthUpperUpRight NoseSneerLeft NoseSneerRight TongueOut".split()
PRE = [
    ("a", "A", "a aa vrcvaa moutha moutha fclmtha あ boca_a"),
    ("i", "I", "i ih vrcvih mouthi fclmthi い bocai"),
    ("u", "U", "u ou vrcvou mouthu fclmthu う bocau"),
    ("e", "E", "e ee eh vrcve mouthe fclmthe え bocae"),
    ("o", "O", "o oh vrcvoh moutho fclmtho お bocao"),
    (
        "blink",
        "Blink",
        "blink eyesclosed eyeclose eyesclose closeeyes parpadeo cerrado ojoscerrados fcleyeclose vrcblink まばたき",
    ),
    ("blink_l", "Blink_L", "blinkl blinkleft eyeblinkleft winkl winkleft leftblink fcleyeclosel ウィンク guinoizq"),
    ("blink_r", "Blink_R", "blinkr blinkright eyeblinkright winkr winkright rightblink fcleyecloser ウィンク右 guinoder"),
    ("joy", "Joy", "joy happy smile feliz alegria alegre fclalljoy 笑い"),
    ("angry", "Angry", "angry anger mad enojado enojo molesto fclallangry 怒り"),
    ("sorrow", "Sorrow", "sorrow sad sadness triste tristeza fclallsorrow 悲しい"),
    ("fun", "Fun", "fun relaxed divertido relajado fclallfun"),
    ("lookleft", "LookLeft", "lookleft mirarizq"),
    ("lookright", "LookRight", "lookright mirarder"),
    ("lookup", "LookUp", "lookup mirararriba"),
    ("lookdown", "LookDown", "lookdown mirarabajo"),
]
RESERVA = {
    "blink": ["blink_l", "blink_r"],
    "a": ["JawOpen"],
    "i": ["MouthStretchLeft", "MouthStretchRight"],
    "u": ["MouthPucker"],
    "o": ["MouthFunnel"],
    "joy": ["MouthSmileLeft", "MouthSmileRight"],
    "sorrow": ["MouthFrownLeft", "MouthFrownRight"],
}
nk = lambda s: re.sub(r"[\s_.\-]", "", re.sub(r"^VRM\.", "", s)).lower()


def ejes_mirada(L):
    """una sola llave por eje ("Mirada_X" de -1 a 1) -> {malla: {LookLeft...: (llave, signo)}}, el signo sale de hacia donde mueve"""
    R = {}
    izq = 0
    for o, _ in L:
        a = next((m.object for m in o.modifiers if m.type == "ARMATURE" and m.object), None) if o.type == "MESH" else None
        if a:  # hacia que lado queda la izquierda del modelo
            for b in a.data.bones:
                q = a.data.bones.get(re.sub("left", "Right", b.name, flags=re.I)) or a.data.bones.get(
                    re.sub(r"([._])L$", r"\1R", b.name)
                )
                if q and q != b:
                    izq += float(np.sign(round((a.matrix_world @ b.head_local).x - (a.matrix_world @ q.head_local).x, 4)))
            break
    izq = -1 if izq < 0 else 1
    for o, _ in L:
        sk = o.data.shape_keys if o.type == "MESH" else None
        for k in sk.key_blocks[1:] if sk else []:
            m = re.fullmatch(
                r"(?:mirada|mirar|look|gaze|eyes?|pupils?|iris|ojos?|eyelook|lookat)(x|y|h|v|horizontal|vertical)", nk(k.name)
            )
            if not m or k.slider_min >= -0.01 or k.mute:
                continue
            a = np.empty(len(k.data) * 3, np.float32)
            b = a.copy()
            k.data.foreach_get("co", a)
            (k.relative_key or sk.key_blocks[0]).data.foreach_get("co", b)
            d = (a - b).reshape(-1, 3).mean(0) @ np.array(o.matrix_world)[:3, :3].T
            h = m.group(1) in ("x", "h", "horizontal")
            v = d[0] * izq if h else d[2]
            if abs(v) < 0.5 * np.linalg.norm(d) or abs(v) < 1e-6:
                continue
            g = 1 if v > 0 else -1
            for n, z in (("LookLeft", g), ("LookRight", -g)) if h else (("LookUp", g), ("LookDown", -g)):
                R.setdefault(o.name, {})[n] = (k.name, z)
    if len({n for x in R.values() for n in x}) < 4:
        return {}
    ya = {nk(k.name) for o, _ in L if o.type == "MESH" and o.data.shape_keys for k in o.data.shape_keys.key_blocks}
    return {} if ya & set(HACIA) or mirada({x: x for x in ya}) else R


def claves(L):
    R = []
    for o, _ in L:
        if o.type == "MESH" and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]:
                if k.name not in R and not k.name.startswith("_") and not k.mute:
                    R.append(k.name)
    return R + sorted({n for x in ejes_mirada(L).values() for n in x})


LADO_OJO = [("l", "left", "izq", "izquierdo"), ("r", "right", "der", "derecho")]
HACIA = {
    "lookleft": ("left", "izq", "izquierda"),
    "lookright": ("right", "der", "derecha"),
    "lookup": ("up", "arriba"),
    "lookdown": ("down", "abajo"),
}


def mirada(por):
    """shape keys de mirada hechas por separado para cada ojo ("L left" y "R left", "eye_up_L"...): {gesto: [claves]}"""
    R = {}
    for p, ds in HACIA.items():
        q = []
        for ls in LADO_OJO:
            q += [
                por[n]
                for x in ("", "eye", "look", "eyelook", "pupil", "iris", "ojo")
                for l in ls
                for d in ds
                for n in (l + x + d, x + l + d, x + d + l)
                if n in por
            ][:1]
        if len(set(q)) == 2:
            R[p] = q
    return R if len(R) == 4 else {}


def expresiones(K, manual):
    """[(nombre, preset, [claves])]"""
    por = {}
    for k in K:
        por.setdefault(nk(k), k)
    mi_ = mirada(por)
    F = [("Neutral", "neutral", [])]
    dado = {}
    usa = set()
    for p, n, al in PRE:
        m = (manual.get(p) or "").strip()
        if m == "-":
            dado[p] = []
            continue
        if m:
            q = [x.strip() for x in m.split(" + ")]
            mal = [x for x in q if x not in K]
            if mal:
                avisar(traduce('Expresión %s: no existe la shape key o cara "%s"') % (n, mal[0]))
            dado[p] = [x for x in q if x in K]
        else:
            dado[p] = next(([por[a]] for a in al.replace("_", "").split() if a in por), None) or mi_.get(p, [])
        usa |= set(dado[p])
    ar = {a: por[a.lower()] for a in ARKIT if a.lower() in por}
    for l, s in (("L", "_L"), ("R", "_R")):  # variantes tipo eyeBlink_L
        for a in ARKIT:
            t = "Left" if l == "L" else "Right"
            if a.endswith(t) and a not in ar and nk(a[: -len(t)]) + l.lower() in por:
                ar[a] = por[nk(a[: -len(t)]) + l.lower()]
    for p, r in RESERVA.items():
        if not dado.get(p) and (manual.get(p) or "") != "-":
            for x in r:
                dado[p] = dado.get(p, []) + (dado.get(x) or ([ar[x]] if x in ar else []))
    for p, n, _ in PRE:
        F.append((n, p, dado.get(p) or []))
    for a in ARKIT:
        if a in ar:
            F.append((a, "unknown", [ar[a]]))
            usa.add(ar[a])
    ya = {f[0].lower() for f in F}
    for k in K:
        n = re.sub(r"^VRM\.", "", k)
        if k not in usa and n.lower() not in ya:
            F.append((n, "unknown", [k]))
            ya.add(n.lower())
    return F


def ojos_por_claves(arm, L, H, manual):
    """True si conviene mirar con las shape keys del modelo y no girando los huesos: los ojos son laminas
    planas con el eje en el centro (al girar solo se tuercen) y el modelo trae las cuatro direcciones"""
    if "leftEye" not in H or "rightEye" not in H:
        return False
    E = {p: k for _, p, k in expresiones(claves(L), manual) if p in HACIA}
    if not all(E.get(p) for p in HACIA):
        return False
    for e in ("leftEye", "rightEye"):
        Q = []
        for o, _ in L:
            g = o.vertex_groups.get(H[e]) if o.type == "MESH" else None
            if g:
                Q += [
                    o.matrix_world @ v.co for v in o.data.vertices if any(x.group == g.index and x.weight > 0.3 for x in v.groups)
                ]
        if len(Q) < 3:
            return False
        Q = np.array(Q)
        c = (Q.min(0) + Q.max(0)) / 2
        t = np.linalg.svd(Q - Q.mean(0), compute_uv=False)
        an = np.ptp(Q, axis=0).max()
        if t[2] > 0.12 * t[0] or np.linalg.norm(np.array(arm.matrix_world @ arm.data.bones[H[e]].head_local) - c) > 0.6 * an:
            return False
    return True


# =============================== FISICAS ===============================
TIPOS = {
    "PELO": ("Pelo", 0.8, 0.12, 0.35),
    "ROPA": ("Ropa / falda", 0.6, 0.25, 0.35),
    "COLA": ("Cola / orejas", 1.2, 0.04, 0.25),
    "CUERDA": ("Cuerda / cadena", 0.4, 0.6, 0.25),
    "SUAVE": ("Cuerpo suave", 2.0, 0.02, 0.4),
    "FIRME": ("Corbata / firme", 2.2, 0.0, 0.4),
    "FALDA": ("Falda con vuelo", 1.5, 0.03, 0.4),
    "CAPA": ("Capa larga", 0.7, 0.2, 0.4),
}
AUTO = [
    ("PELO", r"hair|pelo|kami|bang|flequillo|fringe|ponytail|coleta|mechon|braid|trenza|ahoge"),
    (
        "ROPA",
        r"skirt|falda|suso|sode|manto|mantle|cape|capa|cloth|coat|dress|vestido|sleeve|manga|hood|capucha|scarf|bufanda|ribbon|liston|jacket|chaqueta",
    ),
    ("COLA", r"tail|cola|kemono|catear|earcat|orejita|wing|ala[._]"),
    ("CUERDA", r"chain|cadena|cord|cuerda|string|rope|cable|earring|arete"),
]


def fisicas(arm, cand, pad, H, auto):
    hum = set(H.values())
    F = {}
    for n in cand:
        t = arm.data.bones[n].get("vrm_fisica")
        if t == "NO" or n in hum:
            continue
        if not t and auto:
            t = next((k for k, r in AUTO if re.search(r, re.sub(r"^J_Sec_", "", n), re.I)), None)
        if t in TIPOS:
            F[n] = t
    # solo el primer hueso de cada cadena
    R = {}
    for n, t in F.items():
        p = pad.get(n)
        while p and p not in F and p not in hum:
            p = pad.get(p)
        if not (p in F):
            R.setdefault(t, []).append(n)
    return R, set(F)


# =============================== MATERIALES ===============================
def srgb(c):
    return [float(12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055) for x in [min(max(v, 0), 1) for v in c[:3]]]


def nodo_val(k, fijo, h=0):
    """calcula un enchufe de nodos simple (Value, Math, Mix, Combine XYZ...) sin renderizar"""
    if h > 60:
        raise ValueError
    if not k.is_linked:
        v = k.default_value
        return np.array(v[:3], float) if hasattr(v, "__len__") else float(v)
    l = k.links[0]
    n = l.from_node
    I = [i for i in n.inputs if i.enabled]
    g = lambda i: nodo_val(i, fijo, h + 1)
    x = lambda i: float(np.mean(g(i)))
    if n.type == "REROUTE":
        return g(n.inputs[0])
    if n.type == "VALUE":
        return fijo.get(n.name, float(n.outputs[0].default_value))
    if n.type == "COMBXYZ":
        return np.array([x(i) for i in I[:3]])
    if n.type == "SEPXYZ":
        return float(g(I[0])[list(n.outputs).index(l.from_socket)])
    if n.type == "MATH":
        a = [x(i) for i in I]
        b = a[1] if len(a) > 1 else 0
        o = n.operation
        F = dict(
            ADD=lambda: a[0] + b,
            SUBTRACT=lambda: a[0] - b,
            MULTIPLY=lambda: a[0] * b,
            DIVIDE=lambda: a[0] / b if b else 0.0,
            GREATER_THAN=lambda: float(a[0] > b),
            LESS_THAN=lambda: float(a[0] < b),
            FLOOR=lambda: math.floor(a[0]),
            CEIL=lambda: math.ceil(a[0]),
            ROUND=lambda: math.floor(a[0] + 0.5),
            TRUNC=lambda: math.trunc(a[0]),
            SNAP=lambda: math.floor(a[0] / b) * b if b else 0.0,
            MODULO=lambda: math.fmod(a[0], b) if b else 0.0,
            FLOORED_MODULO=lambda: a[0] % b if b else 0.0,
            FRACT=lambda: a[0] - math.floor(a[0]),
            MINIMUM=lambda: min(a[0], b),
            MAXIMUM=lambda: max(a[0], b),
            MULTIPLY_ADD=lambda: a[0] * b + a[2],
            COMPARE=lambda: float(abs(a[0] - b) <= max(a[2], 1e-5)),
            ABSOLUTE=lambda: abs(a[0]),
        )
        v = float(F[o]())
        return min(max(v, 0), 1) if n.use_clamp else v
    if n.type in ("MIX", "MIX_RGB"):
        if n.blend_type != "MIX" and getattr(n, "data_type", "RGBA") == "RGBA":
            raise ValueError
        f = min(max(x(I[0]), 0), 1)
        return g(I[1]) * (1 - f) + g(I[2]) * f
    if n.type == "VECT_MATH" and n.operation in ("ADD", "SUBTRACT", "MULTIPLY"):
        a, b = g(I[0]), g(I[1])
        return a + b if n.operation == "ADD" else a - b if n.operation == "SUBTRACT" else a * b
    raise ValueError(n.type)


def mapa_val(n, fijo):
    if n.vector_type != "POINT":
        raise ValueError
    v = [nodo_val(n.inputs[k], fijo) * np.ones(3) for k in ("Location", "Rotation", "Scale")]
    if abs(v[1]).max() > 1e-4 or abs(v[2][:2]).min() < 1e-5:
        raise ValueError
    return tuple(round(float(q), 5) for q in (v[2][0], v[2][1], v[0][0], v[0][1]))


def cuenta(t, var):
    """calcula la formula de un driver sin ejecutar codigo: solo numeros, variables y funciones conocidas"""
    F = dict(
        floor=math.floor, ceil=math.ceil, round=round, min=min, max=max, abs=abs, int=int, float=float, sin=math.sin, cos=math.cos
    )
    F.update(sqrt=math.sqrt, trunc=math.trunc, fmod=math.fmod, clamp=lambda x, a=0.0, b=1.0: min(b, max(a, x)))
    B = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.FloorDiv: lambda a, b: a // b,
        ast.Mod: lambda a, b: a % b,
    }
    O_ = {
        ast.Lt: lambda a, b: a < b,
        ast.LtE: lambda a, b: a <= b,
        ast.Gt: lambda a, b: a > b,
        ast.GtE: lambda a, b: a >= b,
        ast.Eq: lambda a, b: a == b,
        ast.NotEq: lambda a, b: a != b,
    }

    def f(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name):
            return var[n.id] if n.id in var else {"pi": math.pi}[n.id]
        if isinstance(n, ast.UnaryOp):
            v = f(n.operand)
            return -v if isinstance(n.op, ast.USub) else (not v) if isinstance(n.op, ast.Not) else v
        if isinstance(n, ast.BinOp):
            return B[type(n.op)](f(n.left), f(n.right))
        if isinstance(n, ast.IfExp):
            return f(n.body) if f(n.test) else f(n.orelse)
        if isinstance(n, ast.Compare) and len(n.ops) == 1:
            return O_[type(n.ops[0])](f(n.left), f(n.comparators[0]))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            return F[n.func.id](*[f(x) for x in n.args])
        raise ValueError(ast.dump(n)[:40])

    return float(f(ast.parse(t.strip(), mode="eval").body))


def controles_uv(o):
    """modificadores UV Warp que cambian de dibujo con un control: [(modificador, nombre del control, reposo, [(u, v)...])]"""
    R = []
    ad = o.animation_data
    for m in o.modifiers if ad and o.type == "MESH" else []:
        if m.type != "UV_WARP" or m.object_from or m.object_to or m.vertex_group:
            continue
        D = {d.array_index: d.driver for d in ad.drivers if d.data_path == 'modifiers["%s"].offset' % m.name}
        if not D:
            continue
        try:
            nom, eje = None, {}
            for i, d in D.items():
                vs = [v for v in d.variables if v.type in ("TRANSFORMS", "SINGLE_PROP") and len(v.targets) == 1]
                if len(vs) != 1 or len(d.variables) != 1 or d.type != "SCRIPTED":
                    raise ValueError("driver")
                v = vs[0]
                t = v.targets[0]
                lo, hi, ini = -1.0, 1.0, 0.0
                q = re.search(r'\["([^"]+)"\]$', t.data_path or "") if v.type == "SINGLE_PROP" else None
                n = t.bone_target if v.type == "TRANSFORMS" else q.group(1) if q else ""
                n = n or (t.id.name if t.id else m.name)
                if v.type == "SINGLE_PROP":
                    lo, hi = -30.0, 70.0
                elif not t.transform_type.startswith("LOC_"):
                    raise ValueError("driver")
                else:
                    c = (t.transform_type[-1]).lower()
                    due = t.id.pose.bones.get(t.bone_target) if t.id and t.id.type == "ARMATURE" and t.bone_target else t.id
                    for k in due.constraints if due else []:
                        if k.type == "LIMIT_LOCATION" and getattr(k, "use_min_" + c) and getattr(k, "use_max_" + c):
                            lo, hi = getattr(k, "min_" + c), getattr(k, "max_" + c)
                nom = nom or n
                V = [round(cuenta(d.expression, {v.name: float(x)}), 5) for x in np.linspace(lo, hi, 801)]
                eje[i] = (list(dict.fromkeys(V)), round(cuenta(d.expression, {v.name: ini}), 5))
            U = eje.get(0, ([float(m.offset[0])], float(m.offset[0])))
            V = eje.get(1, ([float(m.offset[1])], float(m.offset[1])))
            G = [(a, b) for b in sorted(V[0], reverse=True) for a in U[0]]
            if 2 <= len(G) <= 64:
                R.append((m, nom, (U[1], V[1]), G))
        except Exception as e:  # una formula que no se entiende no se adivina
            print("CONTROL UV", o.name, m.name, e)
    return R


def caritas(L):
    """hojas de dibujos movidas con un controlador: {nombre: {material: (escala x, y, mover x, y)}}"""
    R = {}
    for m in dict.fromkeys(x.material for o, _ in L for x in o.material_slots if x.material):
        nt = m.node_tree
        ad = nt.animation_data if nt else None
        if not ad or not ad.drivers:
            continue
        n = mirar_material(m, False)["mapa"]
        if not n:
            continue
        for d in ad.drivers:
            q = re.match(r'nodes\["(.+)"\]\.outputs\[0\]\.default_value', d.data_path)
            if not q:
                continue
            try:
                V = [mapa_val(n, {q.group(1): float(v)}) for v in np.arange(-30, 70.01, 0.25)]
            except Exception:
                continue
            U = list(dict.fromkeys(V))
            if not 2 <= len(U) <= 64:
                continue
            t = next((t for v in d.driver.variables for t in v.targets), None)
            nom = (t.bone_target or (t.id.name if t.id else "")) if t else ""
            q2 = re.search(r'\["([^"]+)"\]$', t.data_path or "") if t else None
            nom = (q2.group(1) if q2 else nom) or m.name
            for i, u in enumerate(U):
                R.setdefault("%s %d" % (nom, i + 1), {})[m.name] = u
    for o, _ in L:
        for w, nom, (u0, v0), G in controles_uv(o):
            for m in {x.material for x in o.material_slots if x.material}:
                if any(m.name == x.material.name and q != o for q, _k in L for x in q.material_slots if x.material):
                    print("CONTROL UV", o.name, "comparte el material", m.name)
                    continue  # moveria tambien a la otra malla
                if mirar_material(m, False)["mapa"]:
                    continue
                for i, (u, v) in enumerate(G):
                    R.setdefault("%s %d" % (nom, i + 1), {})[m.name] = (1.0, 1.0, round(u - u0, 5), round(v - v0, 5))
    return R


def mirar_material(m, avisa=True):
    r = {
        "img": None,
        "uv": None,
        "color": [0.8, 0.8, 0.8],
        "a": 1.0,
        "modo": "OPAQUE",
        "corte": 0.5,
        "doble": not m.use_backface_culling,
        "cerca": False,
        "mapa": None,
    }
    avisar = globals()["avisar"] if avisa else (lambda t: None)
    r["color"] = srgb(m.diffuse_color)
    nt = m.node_tree
    if not nt:
        return r
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if not out:
        return r
    cola = [(out, None)]
    vis = set()
    ims = []
    raros = set()
    prin = None
    transp = False
    col = None
    while cola:
        n, g = cola.pop(0)
        if n in vis:
            continue
        vis.add(n)
        if n.type == "BSDF_PRINCIPLED" and not prin:
            prin = n
        if n.type == "BSDF_TRANSPARENT":
            transp = True
        if n.type == "TEX_IMAGE" and n.image:
            ims.append(n)
            continue
        if n.type in ("MIX_RGB", "MIX", "VALTORGB", "HUE_SAT", "CURVE_RGB", "BRIGHTCONTRAST", "GAMMA"):
            raros.add(n.type)
        if n.type.startswith("TEX_") and n.type != "TEX_IMAGE":
            raros.add(n.type)
        if col is None and not any(i.is_linked for i in n.inputs if i.name in ("Base Color", "Color")):
            i = next((i for i in n.inputs if i.name in ("Base Color", "Color") and i.type == "RGBA"), None)
            if i and n.type in ("BSDF_PRINCIPLED", "EMISSION", "BSDF_DIFFUSE", "BSDF_TOON"):
                col = srgb(i.default_value)
        if n.type == "RGB" and col is None:
            col = srgb(n.outputs[0].default_value)
        if n.type == "GROUP" and n.node_tree:
            go = next((q for q in n.node_tree.nodes if q.type == "GROUP_OUTPUT"), None)
            if go:
                cola.append((go, None))
        I = [
            i
            for i in n.inputs
            if i.is_linked
            and i.name
            not in ("Normal", "Roughness", "Metallic", "Alpha", "Fac", "Factor", "Displacement", "Vector", "Strength", "Height")
        ]
        I.sort(key=lambda i: 0 if i.name in ("Base Color", "Surface", "Shader") else 1 if "olor" in i.name else 2)
        for i in I:
            for l in i.links:
                cola.append((l.from_node, None))
    if col:
        r["color"] = col
    if ims:
        t = ims[0]
        r["img"] = t.image
        r["color"] = [1, 1, 1]
        r["cerca"] = t.interpolation == "Closest"
        if len({x.image for x in ims}) > 1:
            avisar(traduce('Material "%s": usa varias imágenes, exporto solo %s') % (m.name, t.image.name))
        v = t.inputs["Vector"]
        if v.is_linked:
            q = v.links[0].from_node
            if q.type == "UVMAP":
                r["uv"] = q.uv_map or None
            elif q.type == "MAPPING":
                r["mapa"] = q
                z = q.inputs["Vector"]
                z = z.links[0].from_node if z.is_linked else None
                if z and z.type == "UVMAP":
                    r["uv"] = z.uv_map or None
                elif z and z.type != "TEX_COORD":
                    avisar(traduce('Material "%s": la textura usa coordenadas que no viajan') % m.name)
                try:
                    mapa_val(q, {})
                except Exception:
                    r["mapa"] = None
                    avisar(traduce('Material "%s": el nodo Mapping gira o usa algo que no viaja') % m.name)
            elif q.type != "TEX_COORD":
                avisar(traduce('Material "%s": la textura pasa por un nodo %s que no viaja') % (m.name, q.bl_label or q.type))
    if raros:
        avisar(
            traduce('Material "%s": los nodos de color no viajan (%s). Si se ve distinto, hornéalo a una imagen')
            % (m.name, ", ".join(sorted(raros)))
        )
    al = prin.inputs["Alpha"] if prin else None
    mezcla = getattr(m, "surface_render_method", "") == "BLENDED"
    if al is not None and not al.is_linked and al.default_value < 0.99:
        r["a"] = float(al.default_value)
        r["modo"] = "BLEND"
    elif (al is not None and al.is_linked) or (transp and ims):
        r["modo"] = "BLEND" if mezcla else "MASK"
    return r


def png(a):
    h, w, c = a.shape
    f = np.empty((h, w * c + 1), np.uint8)
    f[:, 0] = 2
    r = a.reshape(h, -1).astype(np.int16)
    f[0, 1:] = r[0]
    f[1:, 1:] = (r[1:] - r[:-1]) & 255
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (
        b"\x89PNG\r\n\x1a\n"
        + ck(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if c == 4 else 2, 0, 0, 0))
        + ck(b"IDAT", zlib.compress(f.tobytes(), 7))
        + ck(b"IEND", b"")
    )


def bytes_imagen(im, tope, sat, con):
    if im.source == "TILED":
        avisar(traduce("La imagen %s usa UDIM: solo viaja el primer cuadro") % im.name)
    w, h = im.size
    if not w:
        raise Aviso(traduce('No encuentro la imagen "%s". Ruta: %s') % (im.name, bpy.path.abspath(im.filepath)))
    raw = None
    try:
        raw = bytes(im.packed_file.data) if im.packed_file else open(bpy.path.abspath(im.filepath), "rb").read()
    except Exception:
        pass
    igual = abs(sat - 1) < 1e-3 and abs(con - 1) < 1e-3
    if raw and max(w, h) <= tope and igual and not im.is_dirty:
        if raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[24] == 8:
            return raw, "image/png"
        if raw[:3] == b"\xff\xd8\xff":
            return raw, "image/jpeg"
    if im.is_float:
        avisar(traduce("La imagen %s es HDR/EXR: la convierto a 8 bits") % im.name)
    if max(w, h) > tope:
        im = im.copy()
        k = tope / max(w, h)
        im.scale(max(1, int(w * k)), max(1, int(h * k)))
        w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1].copy()
    if im.is_float:
        c = a[..., :3].clip(0, 1)
        a[..., :3] = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
    if not igual:
        g = (a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
        y = (g + sat * (a[..., :3] - g)).clip(0, 1)
        m = float(g[a[..., 3] > 0.5].mean()) if (a[..., 3] > 0.5).any() else 0.5
        a[..., :3] = m + (y - m) * con
    a = np.rint(a.clip(0, 1) * 255).astype(np.uint8)
    return png(a if a[..., 3].min() < 255 else a[..., :3]), "image/png"


# =============================== CONSTRUIR EL VRM ===============================
def rot_entre(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if c < -0.9999:
        return np.diag([-1.0, 1.0, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


ALTO = [1.0]


def malla_datos(o, modo, pesos_de, respetar):
    """evalua un objeto en reposo -> triangulos y claves, todo en coordenadas del mundo"""
    sc = bpy.context
    for w, _n, r0, _g in controles_uv(o):  # el dibujo de reposo queda fijo: los demas van como expresiones
        o.driver_remove('modifiers["%s"].offset' % w.name)
        w.offset = r0
    me0 = o.data
    K = []
    sk = me0.shape_keys if o.type == "MESH" else None
    for m in list(o.modifiers) if o.type == "MESH" else []:
        if m.type == "ARMATURE":
            o.modifiers.remove(m)
            continue
        m.show_viewport = m.show_render
        if m.type in ("CLOTH", "SOFT_BODY", "PARTICLE_SYSTEM", "DYNAMIC_PAINT", "FLUID", "COLLISION"):
            avisar(traduce('"%s": %s no viaja') % (o.name, m.name))
            o.modifiers.remove(m)
    val = {}
    if sk:
        if sk.animation_data:
            sk.animation_data_clear()
        o.show_only_shape_key = False
        val = {k.name: (k.value if respetar and not k.mute else 0.0) for k in sk.key_blocks[1:]}
        pre = [k.name for k in sk.key_blocks[1:] if abs(k.value) > 0.01 and not k.mute]
        if pre and not respetar:
            avisar(
                traduce('"%s": tenía activas %d shape keys (%s), la exporto con todas en 0')
                % (o.name, len(pre), ", ".join(pre[:3]))
            )
        for k in sk.key_blocks[1:]:
            k.mute = False
            k.slider_min = min(k.slider_min, 0)
            k.slider_max = max(k.slider_max, 1)
            k.value = val[k.name]

    def ev():
        sc.view_layer.update()
        dg = sc.evaluated_depsgraph_get()
        return bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)

    def co(m):
        a = np.empty(len(m.vertices) * 3, np.float32)
        m.vertices.foreach_get("co", a)
        return a.reshape(-1, 3).astype(float)

    me = ev()
    if not len(me.polygons):
        return None
    base = co(me)
    mods = [m for m in o.modifiers if m.show_viewport] if o.type == "MESH" else []
    if sk:
        n0 = len(me0.vertices)
        for k in sk.key_blocks[1:]:
            if k.name.startswith("_"):
                continue
            if not mods:
                a = np.empty(n0 * 3, np.float32)
                k.data.foreach_get("co", a)
                b = np.empty(n0 * 3, np.float32)
                (k.relative_key or sk.key_blocks[0]).data.foreach_get("co", b)
                D = (a - b).reshape(-1, 3).astype(float)
                if k.vertex_group and k.vertex_group in o.vertex_groups:
                    gi = o.vertex_groups[k.vertex_group].index
                    D *= np.array([next((g.weight for g in v.groups if g.group == gi), 0.0) for v in me0.vertices])[:, None]
            else:
                k.value = val[k.name] + 1 if val[k.name] + 1 <= k.slider_max else 1
                dv = k.value - val[k.name]
                m = ev()
                q = co(m)
                bpy.data.meshes.remove(m)
                k.value = val[k.name]
                if len(q) != len(base):
                    avisar(
                        traduce('"%s": un modificador cambia el número de puntos con la shape key %s, la salto')
                        % (o.name, k.name)
                    )
                    continue
                if abs(dv) < 1e-6:
                    continue
                D = (q - base) / dv
            K.append((k.name, D))
    M = np.array(o.matrix_world)
    R = M[:3, :3]
    N3 = np.linalg.inv(R).T if abs(np.linalg.det(R)) > 1e-12 else np.eye(3)
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tm = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("material_index", tm)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    ln = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", ln)
    ln = ln.reshape(-1, 3) @ N3.T
    ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-9)
    tl = tl.reshape(-1, 3)
    ig = o.vertex_groups.find("Tapado por ropa") if o.type == "MESH" else -1
    if ig >= 0:  # piel que nunca se ve: no viaja (borra este grupo de vertices si no quieres esto)
        tp = np.array([any(g.group == ig and g.weight > 0.5 for g in v.groups) for v in me.vertices])
        k_ = ~tp[lv[tl]].all(1)
        tl = tl[k_]
        tm = tm[k_]
        nv_ = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("normal", nv_)
        base[tp] -= (
            nv_.reshape(-1, 3)[tp] * 0.0085 * ALTO[0] / max(abs(o.matrix_world.to_scale().x), 1e-9)
        )  # la piel tapada se encoge un poco para no asomar en los codos
    if np.linalg.det(R) < 0:
        tl = tl[:, ::-1]
    uv = {}
    for u in me.uv_layers:
        a = np.empty(len(me.loops) * 2, np.float32)
        u.uv.foreach_get("vector", a)
        uv[u.name] = a.reshape(-1, 2).copy()
    act = next((u.name for u in me.uv_layers if u.active_render), None)
    gn = [g.name for g in o.vertex_groups]
    W = []
    if modo == "pesos":
        for v in me.vertices:
            d = {}
            for g in v.groups:
                if g.group < len(gn) and g.weight > 1e-4:
                    b = pesos_de.get(gn[g.group])
                    if b is not None:
                        d[b] = d.get(b, 0) + g.weight
            W.append(d)
    mats = [(s.material if s.material else None) for s in o.material_slots] or [None]
    return dict(
        nombre=o.name,
        co=base @ R.T + M[:3, 3],
        K=[(n, D @ R.T) for n, D in K],
        tl=tl,
        tm=tm,
        lv=lv,
        ln=ln,
        uv=uv,
        act=act,
        W=W,
        mats=mats,
        fijo=None if modo == "pesos" else modo,
    )


# =============================== PRUEBA DE MOVIMIENTO ===============================
SIGUE = {"UpperArm": "LowerArm", "LowerArm": "Hand", "UpperLeg": "LowerLeg", "LowerLeg": "Foot"}
partir = lambda h: ("left", h[4:]) if h.startswith("left") else ("right", h[5:]) if h.startswith("right") else ("", h)


def poses_prueba():
    """pose -> (texto, {hueso: hacia donde apunta o cuanto gira}, zonas que deben quedarse quietas)   mirando a -Y"""

    def dos(f):
        return {l + k: v for l, s in (("left", 1), ("right", -1)) for k, v in f(s).items()}

    return {
        "abajo": (
            "al bajar los brazos",
            dos(lambda s: {"UpperArm": (s * 0.3, 0, -0.95), "LowerArm": (s * 0.25, -0.15, -0.95)}),
            "cuello rodilla",
        ),
        "arriba": (
            "al subir los brazos",
            dos(lambda s: {"UpperArm": (s * 0.57, 0, 0.82), "LowerArm": (s * 0.57, 0, 0.82)}),
            "cuello rodilla",
        ),
        "codos": ("al doblar los codos", dos(lambda s: {"UpperArm": (s * 0.5, 0, -0.85), "LowerArm": (s * 0.1, -0.9, 0.35)}), ""),
        "sentadilla": (
            "al agacharse",
            dos(lambda s: {"UpperLeg": (s * 0.2, -0.9, -0.45), "LowerLeg": (s * 0.05, 0.3, -0.95)}),
            "codo cuello torso",
        ),
        "izquierda": (
            "al mover solo el lado izquierdo",
            {"leftUpperLeg": (0.1, -0.9, -0.45), "leftLowerLeg": (0.05, 0.1, -0.95), "leftUpperArm": (0.4, -0.8, 0.1)},
            "right",
        ),
        "derecha": (
            "al mover solo el lado derecho",
            {"rightUpperLeg": (-0.1, -0.9, -0.45), "rightLowerLeg": (-0.05, 0.1, -0.95), "rightUpperArm": (-0.4, -0.8, 0.1)},
            "left",
        ),
        "cabeza": ("al girar la cabeza", {"neck": ("z", 20), "head": ("z", 30)}, "codo cadera rodilla"),
        "cintura": ("al girar la cintura", {"spine": ("z", 20), "chest": ("y", 15)}, "rodilla"),
    }


def giro_eje(e, g):
    e = np.eye(3)["xyz".index(e)]
    g = math.radians(g)
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + math.sin(g) * K + (1 - math.cos(g)) * K @ K


def medir(V, J, W, T, P, par, H, orden, quien):
    """dobla el modelo como lo haria el programa y busca telas estiradas, costuras abiertas y partes que siguen a otra
    V puntos en T mirando a -Y, J y W pesos, T triangulos, quien: malla de cada punto"""
    al = float(np.ptp(V[:, 2]))
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    u = np.unique(np.rint(V / (0.0006 * al)).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    pri = np.zeros(u.max() + 1, int)
    pri[u[::-1]] = np.arange(len(u))[::-1]
    art = {h: P[n] for h, n in H.items()}
    zona = dict(UpperArm="hombro", LowerArm="codo", Hand="codo", UpperLeg="cadera", LowerLeg="rodilla", Foot="rodilla")
    zona.update(neck="cuello", head="cuello", spine="torso", chest="torso")
    pun = [h for h in art if partir(h)[1] in zona]
    zp = np.array([art[h] for h in pun])
    nz = np.array([zona[partir(h)[1]] for h in pun])
    cerca = lambda X: np.concatenate(
        [np.linalg.norm(X[i : i + 20000, None] - zp[None], axis=2).argmin(1) for i in range(0, len(X), 20000)]
    )
    zE, zV = cerca((V[E[:, 0]] + V[E[:, 1]]) / 2), cerca(V)
    pegado = np.zeros(len(V), bool)  # puntos de los propios brazos, piernas, cuello y torso (no el pelo ni la ropa suelta)
    for h in pun:
        l, k = partir(h)
        b = art.get(l + SIGUE[k]) if k in SIGUE else None
        e = art[h] if b is None else b
        t = np.clip((V - art[h]) @ (e - art[h]) / max((e - art[h]) @ (e - art[h]), 1e-9), 0, 1)
        pegado |= np.linalg.norm(V - art[h] - t[:, None] * (e - art[h]), axis=1) < 0.05 * al
    hum = np.isin(np.arange(len(orden)), [i for i, n in enumerate(orden) if n in set(H.values())])
    prin = J[np.arange(len(V)), W.argmax(1)]
    pegado &= hum[prin]
    R = []
    for pose, (_t, mv, quietas) in poses_prueba().items():
        D = {}
        for n in orden:
            D[n] = D[par[n]].copy() if par[n] else np.eye(4)
            h = next((h for h in mv if H.get(h) == n), None)
            if not h:
                continue
            a = D[n][:3, :3] @ P[n] + D[n][:3, 3]
            if isinstance(mv[h][0], str):
                r = giro_eje(*mv[h])
            else:
                l, k = partir(h)
                r = rot_entre(D[n][:3, :3] @ art[l + SIGUE[k]] + D[n][:3, 3] - a, np.array(mv[h], float))
            X = np.eye(4)
            X[:3, :3] = r
            X[:3, 3] = a - r @ a
            D[n] = X @ D[n]
        A = np.einsum("vk,vkij->vij", W, np.array([D[n] for n in orden])[J])
        Q = np.einsum("vij,vj->vi", A[:, :3, :3], V) + A[:, :3, 3]
        L1 = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1)
        d = (L1 - L0) / al
        mal = (d > 0.02) & (L1 > 1.8 * np.maximum(L0, 0.004 * al))
        abre = np.linalg.norm(Q - Q[pri[u]], axis=1) / al > 0.02
        mueve = pegado & (np.linalg.norm(Q - V, axis=1) > 0.015 * al)
        for z in range(len(pun)):
            a = np.flatnonzero(zE == z)
            v = np.flatnonzero(zV == z)
            m = a[mal[a]]
            hall = []
            if len(m) >= 3:
                x = float(np.sort(d[a])[::-1][:6].mean()) * 1000 * math.sqrt(100 * len(m) / len(a))
                hall.append(("estira", x / 50 if len(m) >= 8 else min(x / 50, 2), np.unique(E[m])))
            q = v[abre[v]]
            if len(q) >= 3:
                hall.append(("abre", 1.2 if len(q) < 12 else 2.5, q))
            lado = partir(pun[z])[0]
            if nz[z] in quietas.split() or (lado and lado == quietas):
                k = v[pegado[v]]
                if lado == quietas:  # dos botas que se tocan no son un error: cada una es de su pierna
                    otro = {n for h, n in H.items() if partir(h)[0] and partir(h)[0] != lado}
                    k = k[~np.isin(prin[k], [i for i, n in enumerate(orden) if n in otro])]
                q = k[mueve[k]]
                if len(q) >= 3 and len(q) > 0.08 * len(k):
                    hall.append(("sigue", 1.2 if len(q) < 0.25 * len(k) else 2.5, q))
            for tipo, x, q in hall:
                if x < 1:
                    continue
                g = np.bincount(quien[q]).argmax()
                R.append(dict(zona=str(nz[z]), pose=pose, tipo=tipo, x=round(x, 2), malla=int(g), puntos=q[quien[q] == g]))
    return R


# =============================== VRM 1.0 ===============================
PRE1 = {
    "a": "aa",
    "i": "ih",
    "u": "ou",
    "e": "ee",
    "o": "oh",
    "blink": "blink",
    "blink_l": "blinkLeft",
    "blink_r": "blinkRight",
    "joy": "happy",
    "angry": "angry",
    "sorrow": "sad",
    "fun": "relaxed",
    "lookleft": "lookLeft",
    "lookright": "lookRight",
    "lookup": "lookUp",
    "lookdown": "lookDown",
    "neutral": "neutral",
}
SORPRESA = "surprised surprise sorpresa sorprendido fclallsurprised".split()


def lineal(c):
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3]]


def extensiones_vrm1(j, H, ni, par, orden, E, BG, cho, props, mi, meta, ojos, nodos, ficha={}, xr=90):
    """escribe los mismos datos con las extensiones de VRM 1.0.   nodos: nodo de cada malla"""
    PULGAR = {"ThumbProximal": "ThumbMetacarpal", "ThumbIntermediate": "ThumbProximal"}
    hueso = lambda h: next((h.replace(a, b) for a, b in PULGAR.items() if h.endswith(a)), h)
    # expresiones
    pre, otras = {}, {}
    for e in E:
        x = dict(isBinary=e["isBinary"])
        if e["binds"]:
            x["morphTargetBinds"] = [dict(node=nodos[b["mesh"]], index=b["index"], weight=b["weight"] / 100) for b in e["binds"]]
        if e["materialValues"]:  # la hoja de caras: VRM 0 mide la V desde abajo y VRM 1 desde arriba
            x["textureTransformBinds"] = []
            for m in e["materialValues"]:
                sx, sy, ox, oy = (float(v) for v in m["targetValue"])
                x["textureTransformBinds"].append(dict(material=mi[m["materialName"]], scale=[sx, sy], offset=[ox, 1 - sy - oy]))
        if len(x) == 1:
            continue
        n = PRE1.get(e["presetName"]) or ("surprised" if nk(e["name"]) in SORPRESA else None)
        if n and n not in pre:
            pre[n] = x
        else:
            n = e["name"]
            while n in otras or n in PRE1.values() or n == "surprised":
                n += "_"
            otras[n] = x
    rango = dict(inputMaxValue=xr, outputScale=10 if ojos else 1)
    m1 = dict(
        name=meta["title"],
        version=meta["version"],
        authors=[meta["author"]],
        contactInformation=meta["contactInformation"],
        licenseUrl="https://vrm.dev/licenses/1.0/",
        avatarPermission=PERMISO[meta["allowedUserName"]],
        allowExcessivelyViolentUsage=False,
        allowExcessivelySexualUsage=False,
        commercialUsage="personalProfit" if meta["commercialUssageName"] == "Allow" else "personalNonProfit",
        allowPoliticalOrReligiousUsage=False,
        allowAntisocialOrHateUsage=False,
        creditNotation="required",
        allowRedistribution=False,
        modification="prohibited",
    )
    if meta["reference"]:
        m1["references"] = [meta["reference"]]
    m1.update({k: v for k, v in ficha.items() if v or k not in ("name", "authors", "version")})
    m1 = {k: v for k, v in m1.items() if v != "" and v != []}
    if "texture" in meta:
        m1["thumbnailImage"] = j["textures"][meta["texture"]]["source"]
    ex = {
        "VRMC_vrm": dict(
            specVersion="1.0",
            meta={k: v for k, v in m1.items() if v != ""},
            humanoid=dict(humanBones={hueso(h): dict(node=ni[n]) for h, n in H.items()}),
            firstPerson=dict(meshAnnotations=[dict(node=n, type="auto") for n in nodos]),
            lookAt=dict(
                offsetFromHeadBone=[0, 0.06, 0],
                type="bone" if ojos else "expression",
                rangeMapHorizontalInner=rango,
                rangeMapHorizontalOuter=rango,
                rangeMapVerticalDown=rango,
                rangeMapVerticalUp=rango,
            ),
            expressions={k: v for k, v in (("preset", pre), ("custom", otras)) if v},
        )
    }
    # fisica: una cadena por rama, y ningun hueso en dos cadenas
    hijos = {n: [c for c in orden if par[c] == n] for n in orden}
    punta = {q["name"][:-6]: i for i, q in enumerate(j["nodes"]) if q["name"].endswith("_punta")}
    nombre = {v: k for k, v in ni.items()}
    CH, GRU, SP, vistos = [], [], [], set()
    for c in cho:
        g = []
        for b in c["colliders"]:
            o = b["offset"]
            g.append(len(CH))
            CH.append(dict(node=c["node"], shape=dict(sphere=dict(offset=[o["x"], o["y"], -o["z"]], radius=b["radius"]))))
        GRU.append(dict(colliders=g))
    for b in BG:
        aj = dict(
            hitRadius=b["hitRadius"],
            stiffness=b["stiffiness"],
            gravityPower=b["gravityPower"],
            gravityDir=[0, -1, 0],
            dragForce=b["dragForce"],
        )
        cola = [nombre[b["bones"][0]]]
        while cola:
            n = cola.pop(0)
            if n in vistos:
                continue
            ca = []
            while n and n not in vistos:
                vistos.add(n)
                ca.append(ni[n])
                fin = n
                n, *ramas = hijos[n] or [None]
                cola += ramas
            if fin in punta:
                ca.append(punta[fin])
            if len(ca) > 1:
                q = dict(name="%s_%s" % (b["comment"], nombre[ca[0]]), joints=[dict(node=x, **aj) for x in ca])
                if GRU:
                    q["colliderGroups"] = list(range(len(GRU)))
                SP.append(q)
    if SP:
        ex["VRMC_springBone"] = dict(specVersion="1.0", springs=SP)
        if CH:
            ex["VRMC_springBone"].update(colliders=CH, colliderGroups=GRU)
    # materiales: los mismos valores, con las formulas nuevas de MToon
    for g, p in zip(j["materials"], props):
        f, v, t = p["floatProperties"], p["vectorProperties"], p["textureProperties"].get("_ShadeTexture")
        lo, hi = f["_ShadeShift"], 1 + (f["_ShadeShift"] - 1) * f["_ShadeToony"]
        m = dict(
            specVersion="1.0",
            transparentWithZWrite=False,
            renderQueueOffsetNumber=0,
            shadeColorFactor=lineal(v["_ShadeColor"]),
            shadingShiftFactor=-(lo + hi) / 2,
            shadingToonyFactor=min(1, max(0, (2 - (hi - lo)) / 2)),
            giEqualizationFactor=1 - f["_IndirectLightIntensity"],
            parametricRimColorFactor=[0, 0, 0],
            rimLightingMixFactor=0,
            outlineWidthMode="worldCoordinates" if f["_OutlineWidthMode"] else "none",
            outlineWidthFactor=f["_OutlineWidth"] / 100,
            outlineColorFactor=lineal(v["_OutlineColor"]),
            outlineLightingMixFactor=0,
        )
        if t is not None:
            m["shadeMultiplyTexture"] = dict(index=t)
        g["extensions"]["VRMC_materials_mtoon"] = m
    j["extensions"] = ex
    j["extensionsUsed"] = ["KHR_materials_unlit", "VRMC_materials_mtoon", *ex]


def bolitas(V, T, quien, zona, ejes, al, tope):
    """bolitas de choque que rellenan el torso y los hombros por dentro de la ropa, sin asomar.
    V, T: puntos y triangulos en T   quien: hueso que manda en cada punto (-1 = tiene fisica)
    zona: {hueso: grupo}   ejes: {grupo: (inicio, fin, cuantas)}   tope(c): radio maximo ahi   -> [(hueso, centro, radio)]"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    T = T[(quien[T] >= 0).all(1)]
    if not len(T):
        return []
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    CT = V[T].mean(1)
    ar = np.linalg.norm(N, axis=1)
    N /= np.maximum(ar[:, None], 1e-12)
    arbol = BVHTree.FromPolygons([tuple(x) for x in V], [tuple(int(i) for i in t) for t in T], all_triangles=True)
    gt = np.array([zona.get(int(k), "") for k in quien[T[:, 0]]])
    rng = np.random.default_rng(1)
    R = []
    for g, (a, b, cuantas) in ejes.items():
        q = np.flatnonzero((gt == g) & (ar > 0))
        if len(q) < 20:
            continue
        w = np.sqrt(ar[q])  # ni solo los triangulos grandes ni solo los adornos chiquitos
        q = rng.choice(q, 1400, p=w / w.sum())
        u = rng.dirichlet((1, 1, 1), len(q))
        X = (V[T[q]] * u[:, :, None]).sum(1)
        e = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        t = np.clip((X - a) @ e, 0, np.linalg.norm(b - a))
        D = X - a - t[:, None] * e
        D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)
        fuera = np.array([arbol.ray_cast(Vector(x + d * 0.0015 * al), Vector(d), 0.12 * al)[0] is None for x, d in zip(X, D)])
        X, D, q = X[fuera], D[fuera], q[fuera]
        if len(X) < 20:
            continue
        n = N[q] * np.sign((N[q] * D).sum(1))[:, None]
        n = 0.5 * n + 0.5 * D  # la direccion de afuera, sin hacerle caso a cada pliegue
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        C, RA, CU = [], [], []
        for i in range(0, len(X), max(1, len(X) // 260)):
            for ra in (0.022, 0.032, 0.045, 0.06, 0.08):
                c = X[i] - n[i] * ra * al
                d = np.linalg.norm(X - c, axis=1)
                m = min(ra * al, float(np.percentile(d, 1.5)) + 0.004 * al, tope(c))
                if m < 0.014 * al:
                    continue
                C.append(c)
                RA.append(m)
                CU.append(d < m + 0.009 * al)
        if not C:
            continue
        CU = np.array(CU)
        falta = np.ones(len(X), bool)
        for _ in range(cuantas):
            k = (CU & falta).sum(1)
            i = int(k.argmax())
            if k[i] < 0.025 * len(X):
                break
            falta &= ~CU[i]
            hu = quien[T[q[CU[i]], 0]]
            hu = hu[np.isin(hu, [h for h, z in zona.items() if z == g])]
            R.append((int(np.bincount(hu).argmax()), C[i], RA[i]))
        print("BOLITAS", g, "cubre %.0f%%" % (100 * (1 - falta.mean())), "de", len(X))
    return R


def construir(arm, S, salida):
    sc = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    arm.data.pose_position = "REST"
    if arm.animation_data:
        arm.animation_data_clear()
    if sc.render.use_simplify:
        sc.render.use_simplify = False
    sc.frame_set(sc.frame_current)
    bpy.context.view_layer.update()
    L = mallas_de(arm)
    if not L:
        raise Aviso(traduce('No hay ninguna malla unida a "%s" (con modificador Armature, o hija de un hueso)') % arm.name)
    print("MALLAS", [o.name for o, _ in L])
    z_ = [(o.matrix_world @ __import__("mathutils").Vector(b)).z for o, _ in L for b in o.bound_box]
    ALTO[0] = max(z_) - min(z_)
    H, cand, pad, nec = esqueleto(arm, L, S["huesos"], [b.name for b in arm.data.bones if b.get("vrm_fisica") in TIPOS])
    for e in ("leftEye", "rightEye"):
        if e in H and H[e] not in nec:
            H.pop(e)  # hueso de ojo que no mueve nada
    por_claves = ojos_por_claves(arm, L, H, S["expr"])
    if por_claves:
        print("OJOS: miran con sus shape keys, no girando")
        H.pop("leftEye")
        H.pop("rightEye")
    f = faltan(H)
    if f:
        raise Aviso(traduce("Faltan huesos por asignar: ") + ", ".join(bonito(x) for x in f))
    FI, hf = fisicas(arm, cand, pad, H, S["fis_auto"])
    hum = set(H.values())
    fvf = (S.get("vf") or {}).get("fis")
    if fvf:  # la fisica como este en los paneles de VRM format, mas las cadenas nuevas que ahi todavia no estan
        nue = {t: [n for n in b if n not in fvf["vistos"]] for t, b in FI.items()}
        FI = {t: b for t, b in nue.items() if b}
        for g in fvf["grupos"]:
            for n in g["bones"]:
                if n in cand and n not in hum and not any(n in b for b in FI.values()):
                    FI.setdefault(g["tipo"], []).append(n)
        ra = {n for b in FI.values() for n in b}

        def cuelga(n):
            while n and n not in hum:
                if n in ra:
                    return True
                n = pad.get(n)
            return False

        hf = {n for n in cand if cuelga(n)}
    # --- que huesos viajan
    keep = [n for n in cand if n in nec or n in hum or n in hf]
    ks = set(keep)

    def sub(n):
        p = pad.get(n)
        while p and p not in ks:
            p = pad.get(p)
        return p

    Mw = np.array(arm.matrix_world)
    pto = lambda v: (Mw @ np.array([*v, 1]))[:3]
    mangas = {}  # huesos de manga que el juego movia aparte: siguen al brazo
    for l in ("left", "right"):
        a_, b_ = (pto(arm.data.bones[H[l + k]].head_local) for k in ("UpperArm", "LowerArm"))
        la = np.linalg.norm(b_ - a_)
        for n in list(keep):
            b = arm.data.bones[n]
            if n in hum or n in mangas or b.get("vrm_fisica") in TIPOS:
                continue
            p_ = sub(n)
            q = pto(b.tail_local) - pto(b.head_local)
            if p_ not in {H.get(l + "Shoulder"), H.get("upperChest"), H.get("chest"), H.get("spine"), H.get("neck")} - {None}:
                continue
            if (
                np.linalg.norm(pto(b.head_local) - a_) < 0.35 * la
                and 0.3 * la < np.linalg.norm(q) < 1.6 * la
                and q @ (b_ - a_) / max(np.linalg.norm(q) * la, 1e-9) > 0.93
            ):
                for x in keep:
                    y = x
                    while y and y != n:
                        y = sub(y)
                    if y == n and x not in hum:
                        mangas[x] = (H[l + "UpperArm"], H.get(l + "Shoulder") or p_)
    if mangas:
        print("MANGAS", sorted(mangas))
        keep = [n for n in keep if n not in mangas]
        ks = set(keep)
        hf -= set(mangas)
        FI = {t: [n for n in b if n not in mangas] for t, b in FI.items()}
        FI = {t: b for t, b in FI.items() if b}
    par = {n: sub(n) for n in keep}
    Mw = np.array(arm.matrix_world)
    pos = {n: (Mw @ np.array([*arm.data.bones[n].head_local, 1]))[:3] for n in keep}
    fin = {n: (Mw @ np.array([*arm.data.bones[n].tail_local, 1]))[:3] for n in keep}

    def crear(h, nom, p):  # huesos obligatorios que el rig no tiene
        H[h] = nom
        keep.append(nom)
        ks.add(nom)
        pos[nom] = p.copy()
        fin[nom] = p + np.array([0, 0, 0.05])
        par[nom] = None
        print("CREO HUESO", nom)

    al_ = max(v[2] for v in pos.values()) - min(v[2] for v in pos.values())
    if "spine" in H and np.linalg.norm(pos[H["spine"]] - pos[H["hips"]]) < 0.01 * al_:
        pos[H["hips"]] = (pos[H["hips"]] + (pos[H["leftUpperLeg"]] + pos[H["rightUpperLeg"]]) / 2) / 2
    if "spine" not in H:
        crear("spine", "Extra_Spine", pos[H["hips"]] * 0.6 + pos[H["head"]] * 0.4)
    if "chest" not in H:
        crear("chest", "Extra_Chest", (pos[H["spine"]] + pos[H["head"]]) / 2)
    if "neck" not in H:
        crear("neck", "Extra_Neck", pos[H["head"]] * 1.0)

    def anc(n, a):
        k = 0
        while n and k < 500:
            if n == a:
                return True
            n = par.get(n)
            k += 1
        return False

    pecho = None  # pecho inventado: se lleva la parte alta del torso, para que hombros y torso se inclinen juntos
    if H["chest"] == "Extra_Chest" and H["spine"] != "Extra_Spine":
        pecho = (H["spine"], pos["Extra_Chest"][2], max(0.45 * (pos["Extra_Chest"][2] - pos[H["spine"]][2]), 1e-6))
        for n in keep:
            if n not in H.values() and par[n] == H["spine"] and pos[n][2] > pecho[1] - pecho[2]:
                par[n] = "Extra_Chest"
    par[H["hips"]] = None
    for h in TODOS:
        if h not in H or h == "hips":
            continue
        n = H[h]
        q = h
        while True:
            c = PADRE_H[q]
            e = next((H[x] for x in c if x in H), None)
            if e:
                break
            q = c[-1]
        if not anc(par[n], e) or par[n] is None:
            par[n] = e
        x, hs_ = par[n], set(H.values())  # brazos que cuelgan del cuello o piernas que cuelgan de la espalda: a su sitio
        while x and x not in hs_:
            x = par.get(x)
        if x != e:
            print("HUESO", h, "colgaba de", x, "-> lo paso a", e)
            par[n] = e
        if e.startswith("Extra_") and not anc(par[n], e):
            par[n] = e
        # un hueso inventado se mete entre su padre y sus hijos
        if e.startswith("Extra_"):
            par[n] = e
    for n in keep:
        if par[n] is None and n != H["hips"]:
            par[n] = H["hips"]
    for n in keep:
        x, v = n, set()
        while x:
            if x in v:
                raise Aviso(traduce('El orden de los huesos hace un círculo en "%s": revisa la lista de huesos') % n)
            v.add(x)
            x = par[x]
    orden = []

    def baja(n):
        orden.append(n)
        for c in keep:
            if par[c] == n:
                baja(c)

    baja(H["hips"])
    idx = {n: i for i, n in enumerate(orden)}
    # --- hacia donde mira y tamano
    G = np.eye(3)
    izq, der = pos[H["leftUpperArm"]], pos[H["rightUpperArm"]]
    lat = izq - der
    lat[2] = 0
    if np.linalg.norm(lat) < 1e-6:
        raise Aviso(traduce("Los dos brazos están en el mismo lugar"))
    if lat[0] < abs(lat[1]):
        avisar(traduce("El personaje no mira al frente (-Y): lo giro solo"))
    if lat[0] < 0.985 * np.linalg.norm(lat):
        a = -math.atan2(lat[1], lat[0])
        G = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for q in (pos, fin):
        for n in keep:
            q[n] = G @ q[n]
    # --- pose en T
    D = {n: np.eye(4) for n in orden}
    ang = math.radians(S["brazos"])

    def T(n, v):
        return D[n][:3, :3] @ v + D[n][:3, 3]

    objetivo = {}
    if S["tpose"]:
        for l, s in (("left", 1), ("right", -1)):
            t = np.array([s * math.cos(ang), 0, math.sin(ang)])
            objetivo[H[l + "UpperArm"]] = (H[l + "LowerArm"], t)
            objetivo[H[l + "LowerArm"]] = (H[l + "Hand"], t)
            d = H.get(l + "MiddleProximal") or H.get(l + "IndexProximal")
            if d:
                objetivo[H[l + "Hand"]] = (d, t)
            gr_ = lambda a, b: math.degrees(
                math.acos(max(-1, min(1, float((pos[b] - pos[a]) @ t / max(np.linalg.norm(pos[b] - pos[a]), 1e-9)))))
            )
            if (
                gr_(H[l + "UpperArm"], H[l + "Hand"]) < 6
                and gr_(H[l + "UpperArm"], H[l + "LowerArm"]) < 9
                and gr_(H[l + "LowerArm"], H[l + "Hand"]) < 9
                and (not d or gr_(H[l + "Hand"], d) < 9)
            ):  # ya esta en T: ni se toca
                for k in ("UpperArm", "LowerArm", "Hand"):
                    objetivo.pop(H[l + k], None)
    mov = 0
    for n in orden:
        if par[n]:
            D[n] = D[par[n]].copy()
        if n in objetivo:
            h, t = objetivo[n]
            a, b = T(n, pos[n]), T(n, pos[h])
            if np.linalg.norm(b - a) < 1e-6:
                continue
            R = rot_entre(b - a, t)
            mov = max(mov, math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))))
            X = np.eye(4)
            X[:3, :3] = R
            X[:3, 3] = a - R @ a
            D[n] = X @ D[n]
    print("POSE T: giro maximo %.0f grados" % mov)
    P = {n: T(n, pos[n]) for n in orden}
    P0 = dict(P)
    if S["piernas"]:  # los programas enderezan las piernas: con los huesos ya verticales no se cruzan
        for l in ("left", "right"):
            a, b, c = (H[l + k] for k in ("UpperLeg", "LowerLeg", "Foot"))
            v = P[c] - P[a]
            g_ = math.degrees(math.atan2(math.hypot(v[0], v[1]), abs(v[2])))
            if g_ < 1:
                continue
            m = (P[a] + P[c]) / 2
            print("PIERNA %s: huesos %.0f grados abiertos, los pongo verticales" % (l, g_))
            for n in (a, b, c):
                P[n] = np.array([m[0], m[1], P[n][2]])
            if l + "Toes" in H:
                q = H[l + "Toes"]
                P[q] = np.array([m[0], P[q][1], P[q][2]])
    # --- leer mallas
    EJ = ejes_mirada(L)
    cara = caritas(L)  # antes de leer las mallas, que fijan los controles
    MD = []
    pesos_de = {n: idx[n] for n in orden}
    for n in cand:  # peso en un hueso que no viaja -> su pariente mas cercano
        if n not in pesos_de and sub(n):
            pesos_de[n] = idx[sub(n)]
    cod = {-1 - i: v for i, v in enumerate(mangas.values())}
    for i, n in enumerate(mangas):
        pesos_de[n] = -1 - i
    for o, k in L:
        if o.type != "MESH" and k == "pesos":
            continue
        d = malla_datos(o, k if k else "NADA", pesos_de, S["respetar"])
        if d:
            K_ = dict(d["K"])
            d["K"] += [(n, K_[q] * g) for n, (q, g) in EJ.get(o.name, {}).items() if q in K_]
            MD.append(d)
            if pecho and d["W"]:
                a_, b_ = idx[pecho[0]], idx["Extra_Chest"]
                k_ = np.clip((d["co"][:, 2] - pecho[1] + pecho[2]) / (2 * pecho[2]), 0, 1)
                k_ = k_ * k_ * (3 - 2 * k_)
                for w_, t_ in zip(d["W"], k_):
                    if t_ > 0.001 and a_ in w_:
                        g = w_.pop(a_)
                        w_[b_] = w_.get(b_, 0) + g * t_
                        w_[a_] = g * (1 - t_)
            for w_ in d["W"]:
                for x in [x for x in w_ if x < 0]:
                    g = w_.pop(x)
                    for n_, f in zip(cod[x], (0.85, 0.15)):
                        w_[idx[n_]] = w_.get(idx[n_], 0) + g * f
        else:
            avisar(traduce('"%s" no tiene caras, la salto') % o.name)
    HP = [H[h] for h in TODOS if h in H]
    hp = np.array([pos[n] for n in HP])
    suelto = 0
    zmin = 1e9
    zmax = -1e9
    Da = np.array([D[n] for n in orden])
    mov_y = 0
    for d in MD:
        d["co"] = d["co"] @ G.T
        d["ln"] = d["ln"] @ G.T
        d["K"] = [(n, k @ G.T) for n, k in d["K"]]
        nv = len(d["co"])
        J = np.zeros((nv, 4), np.uint16)
        W = np.zeros((nv, 4))
        if d["fijo"] and d["fijo"] != "NADA":
            if d["fijo"] not in pesos_de:
                avisar(traduce('"%s" cuelga del hueso "%s" que no viaja: lo pego al más cercano') % (d["nombre"], d["fijo"]))
        c0 = int(np.argmin(((hp - d["co"].mean(0)) ** 2).sum(1)))
        for i in range(nv):
            if d["fijo"]:
                q = [(pesos_de.get(d["fijo"], idx[HP[c0]]), 1.0)]
            else:
                q = sorted(d["W"][i].items(), key=lambda x: -x[1])[:4]
                if not q:
                    suelto += 1
                    q = [(idx[HP[int(np.argmin(((hp - d["co"][i]) ** 2).sum(1)))]], 1.0)]
            s = sum(x[1] for x in q)
            for k, (b, w) in enumerate(q):
                J[i, k] = b
                W[i, k] = w / s
        if d["fijo"] == "NADA":
            avisar(traduce('"%s" cuelga del Armature pero sin pesos ni hueso: lo pego a %s') % (d["nombre"], HP[c0]))
        A = np.einsum("vk,vkij->vij", W, Da[J])
        d["co"] = np.einsum("vij,vj->vi", A[:, :3, :3], d["co"]) + A[:, :3, 3]
        d["K"] = [(n, np.einsum("vij,vj->vi", A[:, :3, :3], k)) for n, k in d["K"]]
        ln = np.einsum("vij,vj->vi", A[d["lv"]][:, :3, :3], d["ln"])
        d["ln"] = ln / np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-9)
        d["J"] = J
        d["We"] = W.astype(np.float32)
        zmin = min(zmin, d["co"][:, 2].min())
        zmax = max(zmax, d["co"][:, 2].max())
    if suelto:
        avisar(traduce("%d puntos sin peso: los pego al hueso más cercano") % suelto)
    if S.get("probar") and S["probar"] != "fisica":
        ini = np.cumsum([0] + [len(d["co"]) for d in MD])
        R = medir(
            np.concatenate([d["co"] for d in MD]),
            np.concatenate([d["J"] for d in MD]).astype(int),
            np.concatenate([d["We"] for d in MD]).astype(float),
            np.concatenate([d["lv"][d["tl"].reshape(-1, 3)] + i for d, i in zip(MD, ini)]).astype(int),
            P0,
            par,
            H,
            orden,
            np.repeat(np.arange(len(MD)), np.diff(ini)),
        )
        for r in R:
            r["puntos"] = (r["puntos"][:3000] - ini[r["malla"]]).tolist()
            r["malla"] = MD[r["malla"]]["nombre"]
        print("VRM_PRUEBA " + json.dumps(R))
        print("VRM_OK prueba")
        return
    alto = zmax - zmin
    esc = S["altura"] / alto if S["altura"] > 0 else 1.0
    if S["altura"] <= 0 and not 0.4 < alto < 3.5:
        avisar(traduce("El personaje mide %.2f m: si se ve gigante o diminuto, pon una Altura final") % alto)
    cx = P[H["hips"]]
    org = np.array([cx[0], cx[1], zmin])
    fz = lambda v: (np.asarray(v) - org) * esc
    uno = S.get("formato") == "1"
    if uno:
        gl = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)  # VRM 1: Y arriba, mira a +Z
        gl_inv = lambda v: np.array([v[0], -v[2], v[1]])
    else:
        gl = lambda v: np.stack([-v[..., 0], v[..., 2], v[..., 1]], -1)  # VRM 0: Y arriba, mira a -Z
        gl_inv = lambda v: np.array([-v[0], v[2], v[1]])
    # --- escribir
    BIN = bytearray()
    j = dict(
        asset=dict(version="2.0", generator=MARCA),
        scene=0,
        scenes=[],
        nodes=[],
        meshes=[],
        skins=[],
        materials=[],
        accessors=[],
        bufferViews=[],
        images=[],
        textures=[],
        samplers=[
            dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497),
            dict(magFilter=9728, minFilter=9728, wrapS=10497, wrapT=10497),
        ],
    )

    def vista(b, t=None):
        while len(BIN) % 4:
            BIN.append(0)
        v = dict(buffer=0, byteOffset=len(BIN), byteLength=len(b))
        BIN.extend(b)
        if t:
            v["target"] = t
        j["bufferViews"].append(v)
        return len(j["bufferViews"]) - 1

    CT = {"float32": 5126, "uint16": 5123, "uint32": 5125}

    def acc(a, tipo, t=None, lim=False):
        a = np.ascontiguousarray(a)
        r = dict(bufferView=vista(a.tobytes(), t), componentType=CT[a.dtype.name], count=len(a), type=tipo)
        if lim:
            r["min"] = [float(x) for x in a.min(0)]
            r["max"] = [float(x) for x in a.max(0)]
        j["accessors"].append(r)
        return len(j["accessors"]) - 1

    def disperso(a):
        nz = np.flatnonzero(np.abs(a).max(1) > 1e-7)
        nz = nz if len(nz) else np.array([0])
        if len(nz) * 16 > len(a) * 12:
            return acc(a, "VEC3", None, True)
        i = nz.astype(np.uint16 if len(a) < 65535 else np.uint32)
        v = np.ascontiguousarray(a[nz])
        lo = np.minimum(v.min(0), 0)
        hi = np.maximum(v.max(0), 0)
        j["accessors"].append(
            dict(
                componentType=5126,
                count=len(a),
                type="VEC3",
                min=[float(x) for x in lo],
                max=[float(x) for x in hi],
                sparse=dict(
                    count=len(nz),
                    indices=dict(bufferView=vista(i.tobytes()), componentType=CT[i.dtype.name]),
                    values=dict(bufferView=vista(v.tobytes())),
                ),
            )
        )
        return len(j["accessors"]) - 1

    GP = {n: gl(fz(P[n])) for n in orden}
    nod = j["nodes"]
    nod.append(dict(name="Root", translation=[0, 0, 0], children=[]))
    ni = {n: i + 1 for i, n in enumerate(orden)}
    for n in orden:
        p = par[n]
        nod.append(dict(name=n, translation=[float(x) for x in (GP[n] - (GP[p] if p else 0))]))
        nod[ni[p] if p else 0].setdefault("children", []).append(ni[n])
    punta = []
    for n in orden:  # punta para la fisica del ultimo hueso
        if n in hf and not any(par[c] == n for c in hf):
            q = T(n, fin[n])
            punta += [q, q + (q - P[n]) / max(np.linalg.norm(q - P[n]), 1e-6) * 0.07 / esc]
            nod.append(dict(name=n + "_punta", translation=[float(x) for x in (gl(fz(q)) - GP[n])]))
            nod[ni[n]].setdefault("children", []).append(len(nod) - 1)
    ibm = np.tile(np.eye(4, dtype=np.float32), (len(orden), 1, 1))
    for i, n in enumerate(orden):
        ibm[i, 3, :3] = -GP[n]
    j["skins"].append(
        dict(inverseBindMatrices=acc(ibm.reshape(-1, 16), "MAT4"), joints=[ni[n] for n in orden], skeleton=ni[H["hips"]])
    )
    esc_n = [0]
    # materiales
    tex = {}
    mi = {}
    props = []
    peso = [0]

    def textura(im, cerca):
        k = (im.name, cerca)
        if k not in tex:
            b, mt = bytes_imagen(im, int(S["tope"]), S["sat"], S["con"])
            j["images"].append(dict(name=os.path.splitext(im.name)[0], mimeType=mt, bufferView=vista(b)))
            j["textures"].append(dict(sampler=int(cerca), source=len(j["images"]) - 1))
            tex[k] = len(j["textures"]) - 1
            print("TEXTURA", im.name, len(b) // 1024, "KB")
        return tex[k]

    uvde = {}
    base = {}
    dg = bpy.context.evaluated_depsgraph_get()

    def reposo(m, n):  # donde esta la hoja con los controladores en su sitio
        fijo = {}
        try:
            fijo = {x.name: float(x.outputs[0].default_value) for x in m.evaluated_get(dg).node_tree.nodes if x.type == "VALUE"}
        except Exception:
            pass
        return mapa_val(n, fijo)

    def material(m):
        k = m.name if m else "Sin material"
        if k in mi:
            return mi[k]
        r = (
            mirar_material(m)
            if m
            else dict(
                img=None, uv=None, color=[0.8, 0.8, 0.8], a=1.0, modo="OPAQUE", corte=0.5, doble=True, cerca=False, mapa=None
            )
        )
        uvde[k] = r["uv"]
        base[k] = reposo(m, r["mapa"]) if r["mapa"] else (1.0, 1.0, 0.0, 0.0)
        t = textura(r["img"], r["cerca"]) if r["img"] else None
        lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in r["color"]]
        g = dict(
            name=k,
            pbrMetallicRoughness=dict(baseColorFactor=lin + [r["a"]], metallicFactor=0, roughnessFactor=1),
            alphaMode=r["modo"],
            doubleSided=r["doble"],
            extensions={"KHR_materials_unlit": {}},
        )
        if t is not None:
            g["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=t)
        if r["modo"] == "MASK":
            g["alphaCutoff"] = r["corte"]
        som = S["sombra"] if S["estilo"] == "TOON" else [1, 1, 1]
        mo = ["OPAQUE", "MASK", "BLEND"].index(r["modo"])
        bo = S["contorno"] > 0 and r["modo"] != "BLEND"
        fp = dict(
            _BlendMode=mo,
            _BumpScale=1.0,
            _CullMode=0 if r["doble"] else 2,
            _Cutoff=r["corte"],
            _DebugMode=0,
            _DstBlend=10 if mo == 2 else 0,
            _IndirectLightIntensity=0.05,
            _LightColorAttenuation=0.0,
            _MToonVersion=32,
            _OutlineColorMode=0,
            _OutlineCullMode=1,
            _OutlineLightingMix=0.5,
            _OutlineScaledMaxDistance=1.0,
            _OutlineWidth=S["contorno"] / 10 if bo else 0.0,
            _OutlineWidthMode=1 if bo else 0,
            _ReceiveShadowRate=1.0,
            _RimFresnelPower=1.0,
            _RimLift=1.0,
            _RimLightingMix=0.0,
            _ShadeShift=0.0,
            _ShadeToony=0.97,
            _ShadingGradeRate=1.0,
            _SrcBlend=5 if mo == 2 else 1,
            _UvAnimRotation=0.0,
            _UvAnimScrollX=0.0,
            _UvAnimScrollY=0.0,
            _ZWrite=0 if mo == 2 else 1,
        )
        kw = {}
        if mo == 1:
            kw["_ALPHATEST_ON"] = True
        if mo == 2:
            kw["_ALPHABLEND_ON"] = True
        if bo:
            kw.update(MTOON_OUTLINE_WIDTH_WORLD=True, MTOON_OUTLINE_COLOR_FIXED=True)
        c = r["color"]
        vp = dict(
            _Color=c + [r["a"]],
            _ShadeColor=[a * b for a, b in zip(c, som)] + [1],
            _MainTex=[0, 0, 1, 1],
            _ShadeTexture=[0, 0, 1, 1],
            _EmissionColor=[0, 0, 0, 1],
            _OutlineColor=list(S["color_contorno"]) + [1],
            _RimColor=[0, 0, 0, 1],
        )
        props.append(
            dict(
                name=k,
                shader="VRM/MToon",
                renderQueue=[2000, 2450, 3000][mo],
                floatProperties=fp,
                vectorProperties=vp,
                textureProperties={} if t is None else dict(_MainTex=t, _ShadeTexture=t),
                keywordMap=kw,
                tagMap=dict(RenderType=["Opaque", "TransparentCutout", "Transparent"][mo]),
            )
        )
        j["materials"].append(g)
        mi[k] = len(j["materials"]) - 1
        return mi[k]

    llaves = {}
    tris = 0
    for d in MD:
        prim = []
        tn = [n for n, _ in d["K"]]
        for s in np.unique(d["tm"]):
            m = d["mats"][min(s, len(d["mats"]) - 1)]
            mat = material(m)
            u = d["uv"].get(uvde[m.name if m else "Sin material"] or d["act"])
            if u is None:
                u = np.zeros((len(d["lv"]), 2), np.float32)
            q_ = base[m.name if m else "Sin material"]
            u = u * np.array(q_[:2], np.float32) + np.array(q_[2:], np.float32)
            lo = d["tl"][d["tm"] == s].ravel()
            vi = d["lv"][lo]
            cl = np.hstack([vi[:, None], np.rint(d["ln"][lo] * 2048), np.rint(u[lo] * 65536)]).astype(np.int64)
            _, pr, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True)
            v = vi[pr]
            inv = inv.ravel()
            tris += len(inv) // 3
            A = dict(
                POSITION=acc(gl(fz(d["co"][v])).astype(np.float32), "VEC3", 34962, True),
                NORMAL=acc(gl(d["ln"][lo[pr]]).astype(np.float32), "VEC3", 34962),
                TEXCOORD_0=acc((u[lo[pr]] * [1, -1] + [0, 1]).astype(np.float32), "VEC2", 34962),
                JOINTS_0=acc(d["J"][v], "VEC4", 34962),
                WEIGHTS_0=acc(d["We"][v], "VEC4", 34962),
            )
            q = dict(
                attributes=A,
                indices=acc(inv.astype(np.uint16 if len(v) < 65535 else np.uint32), "SCALAR", 34963),
                material=mat,
                mode=4,
            )
            if tn:
                q["targets"] = [dict(POSITION=disperso((gl(k[v]) * esc).astype(np.float32))) for _, k in d["K"]]
                q["extras"] = dict(targetNames=tn)
            prim.append(q)
        nm = "Malla_%02d" % len(j["meshes"])
        q = dict(name=nm, primitives=prim)
        if tn:
            q["extras"] = dict(targetNames=tn)
        for i, n in enumerate(tn):
            llaves.setdefault(n, []).append(dict(mesh=len(j["meshes"]), index=i, weight=100))
        j["meshes"].append(q)
        nod.append(
            dict(name="Obj_%02d_%s" % (len(j["meshes"]), re.sub(r"\W", "_", d["nombre"])), mesh=len(j["meshes"]) - 1, skin=0)
        )
        esc_n.append(len(nod) - 1)
    j["scenes"] = [dict(nodes=esc_n)]

    # expresiones
    def mover(k):
        R = []
        for mt, (a, b, c, d_) in cara.get(k, {}).items():
            if mt in base:
                A, B_, C_, D_ = base[mt]
                v = [a / A, b / B_, c - C_ * a / A, d_ - D_ * b / B_]
                if max(abs(v[0] - 1), abs(v[1] - 1), abs(v[2]), abs(v[3])) > 1e-4:
                    R.append(dict(materialName=mt, propertyName="_MainTex_ST", targetValue=v))
        return R

    E = []
    for n, p, ks_ in expresiones(list(llaves) + list(cara), S["expr"]):
        mv = [x for k in dict.fromkeys(ks_) for x in mover(k)]
        bi = [b for k in dict.fromkeys(ks_) for b in llaves.get(k, [])]
        if n in cara and not mv:
            continue  # es la cara de reposo
        E.append(dict(name=n, presetName=p, binds=bi, materialValues=mv, isBinary=bool(mv)))
    V = {e["presetName"]: e for e in E if e["presetName"] in ("a", "i", "u", "e", "o")}
    con = [p for p, e in V.items() if e["binds"] or e["materialValues"]]
    if len(con) == 1 and V[con[0]]["binds"] and not V[con[0]]["materialValues"]:
        # una sola boca abierta: las demas vocales la usan tambien, abriendo menos. Si no, al hablar casi no se mueve
        for p, x in (("a", 1), ("i", 0.35), ("u", 0.35), ("e", 0.6), ("o", 1)):
            if p in V and p != con[0] and (S["expr"].get(p) or "") != "-":
                V[p]["binds"] = [dict(b, weight=round(b["weight"] * x)) for b in V[con[0]]["binds"]]
        avisar(traduce("El modelo trae una sola boca abierta (%s): las demás vocales usan esa, abriendo menos") % con[0].upper())
    # fisicas y bolitas de choque
    cho = []
    C = {}
    prop = lambda h, h2, r0: (H.get(h), H.get(h2), r0)
    dom = {}
    for d in MD:
        if d["fijo"]:
            continue
        b = d["J"][np.arange(len(d["J"])), d["We"].argmax(1)]
        for k in np.unique(b):
            dom.setdefault(orden[k], []).append(d["co"][b == k])
    junt = punta + [P[n] for n in orden if n in hf]
    GR = {}
    for t, b in FI.items():  # grosor de cada mechon, para que no se meta en el cuerpo
        for n in b:
            hijos = [k for k in orden if k in hf and anc(k, n)]
            g_ = []
            for k in hijos:
                if k not in dom:
                    continue
                v = np.concatenate(dom[k])
                f = next((P[c] for c in hijos if par[c] == k), T(k, fin[k]))
                e = (f - P[k]) / max(np.linalg.norm(f - P[k]), 1e-6)
                w = v - P[k]
                g_.append(np.percentile(np.linalg.norm(w - np.outer(w @ e, e), axis=1), 60))
            GR[n] = float(np.clip((np.median(g_) if g_ else 0.02 / esc) * 0.7 * esc, 0.01, 0.05))
    grm = max(GR.values(), default=0.02)
    if S["choques"] and FI:
        for h in (
            "head",
            "upperChest",
            "chest",
            "hips",
            "leftUpperArm",
            "rightUpperArm",
            "leftLowerArm",
            "rightLowerArm",
            "leftHand",
            "rightHand",
            "leftUpperLeg",
            "rightUpperLeg",
            "leftLowerLeg",
            "rightLowerLeg",
        ):
            n = H.get(h)
            if not n or n not in dom:
                continue
            v = np.concatenate(dom[n])
            a = P[n]
            if h == "head":
                c = [np.percentile(v, 50, axis=0) * np.array([0, 1, 1]) + a * np.array([1, 0, 0])]
                c[0] = (a + c[0]) / 2 if len(v) < 8 else c[0]
            elif h.endswith("Hand"):
                b = v.mean(0)
                c = [b]
            elif "Arm" in h or "Leg" in h:
                sgte = h.replace("Upper", "Lower") if "Upper" in h else h.replace("LowerArm", "Hand").replace("LowerLeg", "Foot")
                b = P[H[sgte]]
                c = [a + (b - a) * t for t in (0.2, 0.55, 0.9)]
            else:
                c = [v.mean(0) * np.array([0, 1, 1]) + a * np.array([1, 0, 0])]
            bl = []
            for q in c:
                if "Arm" in h or "Leg" in h:
                    e = (b - a) / np.linalg.norm(b - a)
                    w = v - a
                    r = np.percentile(np.linalg.norm(w - np.outer(w @ e, e), axis=1), 50 if "Arm" in h else 35)
                else:
                    r = np.percentile(np.linalg.norm(v - q, axis=1), 20)
                r = float(r) * 0.85
                if junt:
                    r = min(r, min(float(np.linalg.norm(x - q)) for x in junt) - (grm + 0.008) / esc)
                if r * esc > 0.01:
                    o_ = gl(np.asarray(q - a) * esc)
                    bl.append(dict(offset=dict(x=float(o_[0]), y=float(o_[1]), z=float(-o_[2])), radius=float(r * esc)))
            if bl:
                cho.append(dict(node=ni[n], colliders=bl))
        # pelo largo o capa: el torso y los hombros con la ropa puesta
        pelo_ = np.array([P[k] if k in P else T(k, fin[k]) for b_ in FI.get("PELO", []) for k in orden if k in hf and anc(k, b_)])
        if len(pelo_) and "head" in H:
            tor = [H[h] for h in ("hips", "spine", "chest", "upperChest", "neck") if h in H]
            zo = {orden.index(n): "torso" for n in tor}
            ej = {"torso": (P[H["hips"]], P[H.get("neck", H["head"])], 14)}
            for l in ("left", "right"):
                if l + "UpperArm" in H and l + "LowerArm" in H:
                    zo.update({orden.index(H[l + h]): l for h in ("Shoulder", "UpperArm") if l + h in H})
                    ej[l] = (P[H.get(l + "Shoulder", H[l + "UpperArm"])], P[H[l + "LowerArm"]], 7)
            ini = np.cumsum([0] + [len(d["co"]) for d in MD])
            V_ = np.concatenate([d["co"] for d in MD])
            J_ = np.concatenate([d["J"] for d in MD])
            W_ = np.concatenate([d["We"] for d in MD])
            blando = np.isin(J_, [orden.index(n) for n in orden if n in hf])
            qu = J_[np.arange(len(J_)), W_.argmax(1)].astype(int)
            qu[(W_ * blando).sum(1) > 0.3] = -1
            T_ = np.concatenate([d["lv"][d["tl"].reshape(-1, 3)] + i for d, i in zip(MD, ini)]).astype(int)
            otros = np.array([x for x in junt if np.linalg.norm(pelo_ - x, axis=1).min() > 1e-6]) if junt else np.zeros((0, 3))
            al_ = P[H["head"]][2] - V_[:, 2].min()
            gp = min((GR[n] for n in FI["PELO"]), default=0.02) / esc

            def tope(c):  # el pelo se puede apartar un poco de la ropa; la falda y la capa no
                a_ = float(np.linalg.norm(pelo_ - c, axis=1).min()) - gp + 0.012 * al_
                return min(a_, float(np.linalg.norm(otros - c, axis=1).min()) - (grm + 0.008) / esc) if len(otros) else a_

            BO = bolitas(V_, T_, qu, zo, ej, al_, tope)
            quita = {ni[H[h]] for h in ("upperChest", "chest", "leftUpperArm", "rightUpperArm") if h in H} if BO else set()
            cho = [x for x in cho if x["node"] not in quita]
            for k in sorted({b_[0] for b_ in BO}):
                bl = []
                for _k, q, r in [b_ for b_ in BO if b_[0] == k]:
                    o_ = gl(np.asarray(q - P[orden[k]]) * esc)
                    bl.append(dict(offset=dict(x=float(o_[0]), y=float(o_[1]), z=float(-o_[2])), radius=float(r * esc)))
                cho.append(dict(node=ni[orden[k]], colliders=bl))
    G4 = np.eye(4)
    G4[:3, :3] = G
    if fvf and fvf["choques"] is not None:  # las bolitas de los paneles, llevadas a la pose en T
        por = {}
        for k in fvf["choques"]:
            n = k["hueso"]
            if n not in ni or n not in D:
                continue
            q = (D[n] @ G4 @ np.array([*k["pos"], 1]))[:3]
            o_ = gl(np.asarray(q - P[n]) * esc)
            por.setdefault(n, []).append(
                dict(offset=dict(x=float(o_[0]), y=float(o_[1]), z=float(-o_[2])), radius=float(k["r"] * esc))
            )
        cho = [dict(node=ni[n], colliders=b) for n, b in por.items()]
    BG = []
    for t, b in FI.items():
        _, st, gr, dr = TIPOS[t]
        BG += [
            dict(
                comment=t,
                stiffiness=st,
                gravityPower=gr,
                gravityDir=dict(x=0, y=-1, z=0),
                dragForce=dr,
                center=-1,
                hitRadius=GR[n],
                bones=[ni[n]],
                colliderGroups=list(range(len(cho))),
            )
            for n in b
        ]
    if fvf:
        de = {n: g for g in fvf["grupos"] for n in g["bones"]}
        for q in BG:
            g = de.get(nod[q["bones"][0]]["name"])
            if g:
                q.update(
                    comment=g["nombre"] or q["comment"],
                    stiffiness=g["st"],
                    gravityPower=g["gr"],
                    dragForce=g["dr"],
                    hitRadius=g["r"] * esc,
                )
    if S.get("probar") == "fisica":  # para llenar los paneles de VRM format: en el sitio original del modelo
        en = {n: b.name for n in orden for b in arm.data.bones if b.name == n}
        CH_ = []
        for g in cho:
            n = orden[[ni[x] for x in orden].index(g["node"])]
            k = n
            while k and k not in en:
                k = par[k]
            for b in g["colliders"]:
                v = b["offset"]
                q = P[n] + gl_inv(np.array([v["x"], v["y"], -v["z"]])) / esc
                q = np.linalg.inv(D[n] @ G4) @ np.array([*q, 1])
                CH_.append(dict(hueso=k, pos=q[:3].tolist(), r=b["radius"] / esc))
        GRU = [
            dict(
                nombre="%s: %s" % (q["comment"], nod[q["bones"][0]]["name"]),
                bones=[nod[q["bones"][0]]["name"]],
                st=q["stiffiness"],
                gr=q["gravityPower"],
                dr=q["dragForce"],
                r=q["hitRadius"] / esc,
            )
            for q in BG
        ]
        print("VRM_PRUEBA " + json.dumps(dict(grupos=GRU, choques=CH_)))
        print("VRM_OK fisica")
        return
    # ficha
    foto = -1
    vf = S.get("vf") or {}
    if S["foto"] or vf.get("foto"):
        try:
            im = bpy.data.images[vf["foto"]] if vf.get("foto") else bpy.data.images.load(S["foto"])
            b, mt = bytes_imagen(im, 1024, 1, 1)
            j["images"].append(dict(name="Miniatura", mimeType=mt, bufferView=vista(b)))
            j["textures"].append(dict(sampler=0, source=len(j["images"]) - 1))
            foto = len(j["textures"]) - 1
        except Exception:
            avisar(traduce("No pude leer la miniatura"))
    elif S["foto_auto"]:
        t_ = tempfile.mkdtemp(prefix="vrmfoto_")
        try:
            b = sacar_foto(MD, H, P0, par, orden, {k: (uvde[k], base[k]) for k in base}, S, os.path.join(t_, "foto.jpg"))
            j["images"].append(dict(name="Miniatura", mimeType="image/jpeg", bufferView=vista(b)))
            j["textures"].append(dict(sampler=0, source=len(j["images"]) - 1))
            foto = len(j["textures"]) - 1
            print("FOTO %d KB" % (len(b) // 1024))
        except Exception as e_:
            avisar(traduce("No pude sacar la foto (%s). El VRM sale igual, sin miniatura") % e_)
        finally:
            shutil.rmtree(t_, ignore_errors=True)
    meta = dict(
        title=S["titulo"] or arm.name,
        version=S["version"],
        author=S["autor"] or "Desconocido",
        contactInformation=S["contacto"],
        reference=S["origen"],
        texture=foto,
        allowedUserName=S["quien"],
        violentUssageName="Disallow",
        sexualUssageName="Disallow",
        commercialUssageName=S["comercial"],
        otherPermissionUrl="",
        licenseName="Redistribution_Prohibited",
        otherLicenseUrl="",
    )
    vacio = ("title", "author", "version")  # sin esto el VRM no vale: si estan vacios se quedan los de aqui
    meta.update({k: v for k, v in vf.get("m0", {}).items() if v or k not in vacio})
    if foto < 0:
        meta.pop("texture")
    ojos = "leftEye" in H and "rightEye" in H
    cur = dict(curve=[0, 0, 0, 1, 1, 1, 1, 0], xRange=90 if ojos else 30, yRange=10 if ojos else 1)
    if uno:
        extensiones_vrm1(j, H, ni, par, orden, E, BG, cho, props, mi, meta, ojos, esc_n[1:], vf.get("m1", {}), 90 if ojos else 30)
    else:
        j["extensions"] = {
            "VRM": dict(
                exporterVersion=MARCA,
                specVersion="0.0",
                meta=meta,
                humanoid=dict(
                    humanBones=[dict(bone=h, node=ni[n], useDefaultValues=True) for h, n in H.items()],
                    armStretch=0.05,
                    legStretch=0.05,
                    upperArmTwist=0.5,
                    lowerArmTwist=0.5,
                    upperLegTwist=0.5,
                    lowerLegTwist=0.5,
                    feetSpacing=0,
                    hasTranslationDoF=False,
                ),
                firstPerson=dict(
                    firstPersonBone=ni[H["head"]],
                    firstPersonBoneOffset=dict(x=0, y=0.06, z=0),
                    meshAnnotations=[dict(mesh=i, firstPersonFlag="Auto") for i in range(len(j["meshes"]))],
                    lookAtTypeName="Bone" if ojos else "BlendShape",
                    lookAtHorizontalInner=cur,
                    lookAtHorizontalOuter=cur,
                    lookAtVerticalDown=cur,
                    lookAtVerticalUp=cur,
                ),
                blendShapeMaster=dict(blendShapeGroups=E),
                secondaryAnimation=dict(boneGroups=BG, colliderGroups=cho),
                materialProperties=props,
            )
        }
        j["extensionsUsed"] = ["KHR_materials_unlit", "VRM"]
    for k in ("images", "textures"):
        if not j[k]:
            j.pop(k)
    while len(BIN) % 4:
        BIN.append(0)
    j["buffers"] = [dict(byteLength=len(BIN))]
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    out = (
        b"glTF"
        + struct.pack("<II", 2, 28 + len(js) + len(BIN))
        + struct.pack("<I", len(js))
        + b"JSON"
        + js
        + struct.pack("<I", len(BIN))
        + b"BIN\0"
        + bytes(BIN)
    )
    with open(salida + ".tmp", "wb") as f_:
        f_.write(out)
    os.replace(salida + ".tmp", salida)
    print(
        "VRM_OK "
        + traduce("%.1f MB, %d huesos, %d triángulos, %d expresiones, %d físicas")
        % (
            len(out) / 1048576,
            len(orden),
            tris,
            sum(bool(e["binds"] or e["materialValues"]) for e in E),
            sum(len(b) for b in FI.values()),
        )
    )


# =============================== HOJA DE CARAS ===============================
def crear_hoja(o, polis, arm, nombre, px, py, columnas, total):
    """las caras elegidas pasan a un material propio que se desliza por la hoja con la propiedad arm[nombre]"""
    m0 = o.material_slots[o.data.polygons[polis[0]].material_index].material if o.material_slots else None
    r = mirar_material(m0, False) if m0 else {"img": None}
    if not r["img"]:
        raise Aviso(traduce("Esas caras no tienen una textura"))
    w, h = r["img"].size
    m = m0.copy()
    m.name = nombre
    nt = m.node_tree
    t = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image == r["img"]), None)
    if not t:
        raise Aviso(traduce("La textura está dentro de un grupo de nodos: sácala del grupo"))
    N = nt.nodes.new
    K = nt.links.new

    def mate(op, a, b=None):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                K(v, n.inputs[i])
        return n.outputs[0]

    v = N("ShaderNodeValue")
    v.name = v.label = nombre
    e = mate("FLOOR", mate("ADD", mate("MINIMUM", mate("MAXIMUM", v.outputs[0], 0), total - 1), 0.001))
    x = mate("MULTIPLY", mate("FLOORED_MODULO", e, columnas), px / w)
    y = mate("MULTIPLY", mate("FLOOR", mate("DIVIDE", mate("ADD", e, 0.001), columnas)), -py / h)
    c = N("ShaderNodeCombineXYZ")
    K(x, c.inputs[0])
    K(y, c.inputs[1])
    mp = N("ShaderNodeMapping")
    K(c.outputs[0], mp.inputs["Location"])
    if r["uv"]:
        u = N("ShaderNodeUVMap")
        u.uv_map = r["uv"]
        K(u.outputs[0], mp.inputs["Vector"])
    else:
        u = N("ShaderNodeTexCoord")
        K(u.outputs["UV"], mp.inputs["Vector"])
    K(mp.outputs[0], t.inputs["Vector"])
    arm[nombre] = 0
    arm.id_properties_ui(nombre).update(min=0, max=total - 1, description=traduce("Qué dibujo de la hoja se ve"))
    d = v.outputs[0].driver_add("default_value").driver
    d.type = "SUM"
    q = d.variables.new()
    q.type = "SINGLE_PROP"
    q.targets[0].id = arm
    q.targets[0].data_path = '["%s"]' % nombre
    o.data.materials.append(m)
    i = len(o.data.materials) - 1
    for p in polis:
        o.data.polygons[p].material_index = i
    o.data.update()
    arm.update_tag()
    return m


# =============================== ABRIR .DAE (Blender 5 ya no puede) ===============================
def importar_dae(ruta, altura=0.0):
    import xml.etree.ElementTree as ET
    from urllib.parse import unquote
    from mathutils import Vector

    R = ET.parse(ruta).getroot()
    for e in R.iter():
        e.tag = e.tag.split("}")[-1]
    ID = {e.get("id"): e for e in R.iter() if e.get("id")}
    ref = lambda u: ID.get((u or "").lstrip("#"))
    fl = lambda t: np.array((t or "").split(), float)
    dire = os.path.dirname(ruta)
    ax = (R.findtext(".//up_axis") or "").strip()
    un = R.find(".//asset/unit")
    esc = float(un.get("meter") or 1) if un is not None else 1.0
    A = np.eye(4) if ax == "Z_UP" else np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
    A[:3] *= esc
    if not ax:  # no dice cual eje es arriba: se mira hacia donde queda la cabeza o el lado largo
        e = [
            fl(x.text).reshape(-1, 3)
            for x in R.iter("float_array")
            if "position" in (x.get("id") or "").lower()
            and len((x.text or "").split()) % 3 == 0
            and len((x.text or "").split()) > 30
        ]
        v = np.ptp(np.concatenate(e), axis=0) if e else np.array([0, 1, 0])
        ax = "Z_UP" if v[2] > 1.15 * v[1] else "Y_UP"
        dudoso = True
        A = np.eye(4) if ax == "Z_UP" else np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
        A[:3] *= esc
    else:
        dudoso = False
    # imagenes y materiales
    ims = {}

    def imagen(e):
        if e is None:
            return None
        if e.get("id") in ims:
            return ims[e.get("id")]
        q = e.find("init_from")
        f = (q.findtext("ref") or q.text or "").strip() if q is not None else ""
        f = unquote(re.sub(r"^file:/*", "", f)).replace("\\", "/")
        im = None
        for c in (
            os.path.join(dire, f),
            f,
            os.path.join(dire, os.path.basename(f)),
            os.path.join(dire, "textures", os.path.basename(f)),
        ):
            if f and os.path.isfile(c):
                im = bpy.data.images.load(c, check_existing=True)
                break
        if im is None:
            avisar(traduce('No encuentro la textura "%s" junto al .dae') % os.path.basename(f))
        ims[e.get("id")] = im
        return im

    mats = {}

    def material(i):
        if i in mats:
            return mats[i]
        e = ref(i)
        m = bpy.data.materials.new((e.get("name") or i) if e is not None else "Material")
        mats[i] = m
        if m.node_tree is None:
            m.use_nodes = True
        q = e.find("instance_effect") if e is not None else None
        fx = ref(q.get("url")) if q is not None else None
        if fx is None:
            return m
        sid = {x.get("sid"): x for x in fx.iter("newparam")}
        d = next((x for k in ("diffuse", "emission", "ambient") for x in fx.iter(k) if x.find("texture") is not None), None)
        im = None
        if d is not None:
            k = d.find("texture").get("texture")
            for _ in range(4):
                x = sid.get(k)
                if x is None:
                    im = imagen(ref(k))
                    break
                g = x.find(".//instance_image")
                h = x.find(".//init_from")
                g2 = x.find(".//source")
                if g is not None:
                    im = imagen(ref(g.get("url")))
                    break
                if h is not None:
                    im = imagen(ref((h.findtext("ref") or h.text or "").strip()))
                    break
                k = (g2.text or "").strip() if g2 is not None else None
        nn = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
        ar = [f for f in os.listdir(dire) if f.lower().endswith((".png", ".jpg", ".jpeg", ".tga", ".bmp"))]
        ot = [f for f in ar if nn(m.name).startswith(nn(f)) and len(nn(f)) > 6]
        if im and len(ot) == 1 and nn(ot[0]) != nn(os.path.basename(im.filepath)):
            avisar(
                traduce("El material %s apuntaba a %s, pero por su nombre le toca %s: uso esa")
                % (m.name, os.path.basename(im.filepath), ot[0])
            )
            im = bpy.data.images.load(os.path.join(dire, ot[0]), check_existing=True)
        P = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        P.inputs["Roughness"].default_value = 1
        if im:
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = im
            t.location = (-320, 300)
            m.node_tree.links.new(t.outputs[0], P.inputs["Base Color"])
            if max(im.size) <= 512:
                t.interpolation = "Closest"
            if im.channels == 4:
                a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                im.pixels.foreach_get(a)
                if a[3::4].min() < 0.5:
                    m.node_tree.links.new(t.outputs[1], P.inputs["Alpha"])
        else:
            c = next((x.find("color") for x in fx.iter("diffuse") if x.find("color") is not None), None)
            if c is not None:
                v = fl(c.text)[:3]
                P.inputs["Base Color"].default_value = [
                    *[float(z / 12.92 if z <= 0.04045 else ((z + 0.055) / 1.055) ** 2.4) for z in v],
                    1,
                ]
        return m

    # nodos
    def mat(n):
        M = np.eye(4)
        for c in n:
            v = fl(c.text) if c.tag in ("translate", "rotate", "scale", "matrix") else None
            X = np.eye(4)
            if c.tag == "matrix":
                X = v.reshape(4, 4)
            elif c.tag == "translate":
                X[:3, 3] = v
            elif c.tag == "scale":
                X[:3, :3] = np.diag(v)
            elif c.tag == "rotate":
                a = math.radians(v[3])
                k = v[:3] / max(np.linalg.norm(v[:3]), 1e-9)
                K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
                X[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
            else:
                continue
            M = M @ X
        return M

    J = []
    jn = {}
    piezas = []  # J: (nombre, padre, matriz mundo)

    def anda(n, M, p):
        M = M @ mat(n)
        if n.get("type") == "JOINT":
            b = nom = n.get("name") or n.get("sid") or n.get("id") or "hueso"
            k = 1
            while nom in [x[0] for x in J]:
                nom = "%s.%03d" % (b, k)
                k += 1
            J.append([nom, p, M])
            i = len(J) - 1
            p = i
            for x in (n.get("id"), n.get("name"), n.get("sid")):
                if x:
                    jn[x] = i if x == n.get("sid") else jn.get(x, i)
        for q in n:
            if q.tag in ("instance_geometry", "instance_controller"):
                piezas.append((n.get("name") or "Malla", q, M, p))
            elif q.tag == "instance_node" and ref(q.get("url")) is not None:
                anda(ref(q.get("url")), M, p)
        for c in n.findall("node"):
            anda(c, M, p)

    vs = R.find(".//scene/instance_visual_scene")
    vs = ref(vs.get("url")) if vs is not None else None
    if vs is None:
        vs = R.find(".//visual_scene")
    if vs is None:
        raise Aviso(traduce("El .dae no tiene escena"))
    for n in vs.findall("node"):
        anda(n, np.eye(4), None)
    fuente = lambda i: (
        lambda e: (
            (fl(e.find("float_array").text).reshape(-1, int(e.find(".//accessor").get("stride") or 1)))
            if e is not None and e.find("float_array") is not None
            else None
        )
    )(ref(i))
    if dudoso and J:
        al = lambda k: [x[2][:3, 3] for x in J if AL.get(re.sub(r"\d+$", "", pelar(x[0])[1])) == k]
        c, p_ = al("head"), al("Foot") or al("LowerLeg")
        if c and p_:
            v = np.mean(c, 0) - np.mean(p_, 0)
            ax = "Z_UP" if abs(v[2]) > abs(v[1]) else "Y_UP"
            A = np.eye(4) if ax == "Z_UP" else np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
            A[:3] *= esc
    objs = []
    for nom, q, M, p in piezas:
        g = ref(q.get("url"))
        bs = np.eye(4)
        W = None
        if q.tag == "instance_controller":
            sk = g.find("skin") if g is not None else None
            if sk is None:
                avisar(traduce('"%s": tipo de deformación no soportado') % nom)
                continue
            g = ref(sk.get("source"))
            b = sk.find("bind_shape_matrix")
            bs = fl(b.text).reshape(4, 4) if b is not None else bs
            M = np.eye(4)
            I = {i.get("semantic"): i.get("source") for i in sk.find("joints")}
            e = ref(I["JOINT"])
            ns = (e.findtext("Name_array") or e.findtext("IDREF_array") or "").split()
            ib = fuente(I["INV_BIND_MATRIX"])
            vw = sk.find("vertex_weights")
            I = {i.get("semantic"): (int(i.get("offset")), i.get("source")) for i in vw.findall("input")}
            for k, x in enumerate(ns):
                if x in jn and ib is not None:
                    J[jn[x]][2] = np.linalg.inv(ib.reshape(-1, 4, 4)[k])
            wa = fuente(I["WEIGHT"][1]).ravel()
            vc = np.array(vw.findtext("vcount").split(), int)
            v = np.array((vw.findtext("v") or "").split(), int).reshape(-1, max(x[0] for x in I.values()) + 1)
            W = []
            k = 0
            for c in vc:
                W.append([(jn.get(ns[z[I["JOINT"][0]]]), wa[z[I["WEIGHT"][0]]]) for z in v[k : k + c] if z[I["JOINT"][0]] >= 0])
                k += c
        me = g.find("mesh") if g is not None else None
        if me is None:
            continue
        bm = {x.get("symbol"): (x.get("target") or "").lstrip("#") for x in q.iter("instance_material")}
        vi = {i.get("semantic"): i.get("source") for i in me.find("vertices").findall("input")}
        P = fuente(vi["POSITION"])[:, :3]
        F = []
        FN = []
        FU = []
        FM = []
        ml = []
        for pr in me:
            if pr.tag not in ("triangles", "polylist", "polygons"):
                if pr.tag in ("tristrips", "trifans"):
                    avisar(traduce('"%s": usa %s, esa parte no la leo') % (nom, pr.tag))
                continue
            I = {}
            for i in pr.findall("input"):
                I.setdefault(i.get("semantic"), (int(i.get("offset")), i.get("source")))
            st = max(int(i.get("offset")) for i in pr.findall("input")) + 1
            ps = [np.array((x.text or "").split(), int).reshape(-1, st) for x in pr.findall("p")]
            if not ps:
                continue
            a = np.concatenate(ps)
            vc = (
                [3] * (len(a) // 3)
                if pr.tag == "triangles"
                else [len(x) for x in ps] if pr.tag == "polygons" else [int(x) for x in pr.findtext("vcount").split()]
            )
            no = (
                fuente(I["NORMAL"][1])[a[:, I["NORMAL"][0]]]
                if "NORMAL" in I
                else fuente(vi["NORMAL"])[a[:, I["VERTEX"][0]]] if "NORMAL" in vi else None
            )
            uv = (
                fuente(I["TEXCOORD"][1])[a[:, I["TEXCOORD"][0]], :2]
                if "TEXCOORD" in I
                else fuente(vi["TEXCOORD"])[a[:, I["VERTEX"][0]], :2] if "TEXCOORD" in vi else np.zeros((len(a), 2))
            )
            ma = material(bm.get(pr.get("material")) or pr.get("material") or "Material")
            if ma not in ml:
                ml.append(ma)
            k = 0
            for c in vc:
                f = a[k : k + c, I["VERTEX"][0]]
                if len(set(f)) == c:
                    F.append([int(x) for x in f])
                    FU += list(uv[k : k + c])
                    FN += list(no[k : k + c]) if no is not None else [None] * c
                    FM.append(ml.index(ma))
                k += c
        if not F:
            continue
        T = A @ M @ bs
        P = P @ T[:3, :3].T + T[:3, 3]
        N3 = np.linalg.inv(T[:3, :3]).T
        d = bpy.data.meshes.new(nom)
        d.from_pydata([tuple(x) for x in P], [], F)
        for m in ml:
            d.materials.append(m)
        u = d.uv_layers.new(name="UVMap")
        u.uv.foreach_set("vector", np.array(FU, np.float32).ravel())
        d.polygons.foreach_set("material_index", FM)
        d.polygons.foreach_set("use_smooth", [True] * len(F))
        if all(x is not None for x in FN):
            z = np.array(FN) @ N3.T
            z /= np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-9)
            d.normals_split_custom_set([tuple(x) for x in z])
        o = bpy.data.objects.new(nom, d)
        bpy.context.collection.objects.link(o)
        objs.append((o, W, p))
    if not objs:
        raise Aviso(traduce("El .dae no trae mallas que pueda leer"))
    pts = np.concatenate([np.array([v.co for v in o.data.vertices]) for o, _, _ in objs])
    al = np.ptp(pts[:, 2])
    k = altura / al if altura > 0 else (1.5 / al if not 0.3 < al < 4 else 1.0)
    if abs(k - 1) > 1e-4:
        avisar(traduce("El modelo medía %.1f m: lo escalé a %.2f m") % (al, al * k))
        for o, _, _ in objs:
            c = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", c)
            o.data.vertices.foreach_set("co", c * k)
            o.data.update()
    al *= k
    arm = None
    if J:
        ad = bpy.data.armatures.new("Armature")
        arm = bpy.data.objects.new(os.path.splitext(os.path.basename(ruta))[0], ad)
        bpy.context.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        H = [(A @ x[2])[:3, 3] * k for x in J]
        E = []
        for i, (n, p, _) in enumerate(J):
            b = ad.edit_bones.new(n)
            b.head = Vector(H[i])
            hs = [H[q] for q in range(len(J)) if J[q][1] == i and np.linalg.norm(H[q] - H[i]) > 0.01 * al]
            d_ = (
                hs[0] - H[i]
                if len(hs) == 1
                else (
                    (H[i] - H[p]) * 0.5
                    if p is not None and not hs and np.linalg.norm(H[i] - H[p]) > 0.01 * al
                    else np.array([0, 0, 0.06 * al])
                )
            )
            b.tail = Vector(H[i] + d_)
            E.append(b)
        for i, (n, p, _) in enumerate(J):
            if p is not None:
                E[i].parent = E[p]
        nm = [b.name for b in E]
        bpy.ops.object.mode_set(mode="OBJECT")
        for o, W, p in objs:
            if W is None:
                W = [[(p if p is not None else 0, 1.0)]] * len(o.data.vertices)
            G = {}
            for v, q in enumerate(W):
                for j, w in q:
                    if j is not None and w > 0:
                        if j not in G:
                            G[j] = o.vertex_groups.new(name=nm[j])
                        G[j].add([v], float(w), "ADD")
            o.parent = arm
            o.modifiers.new("Armature", "ARMATURE").object = arm
    return arm, [o for o, _, _ in objs]


# =============================== CREAR ESQUELETO (modelos sin huesos) ===============================
def es_pelo(t):
    return bool(
        re.search(
            r"(^|[^a-z])(hair|pelo|cabello|flequillo|bangs?|coleta|ponytail|twintail)",
            re.sub(r"(?<=[a-z])(?=[A-Z])", "_", t or "").lower(),
        )
    )


def es_cara(o):
    """la malla es de la cara (ojos, boca, cejas...) segun sus nombres"""
    t = " ".join([o.name] + [q.name for q in o.data.materials if q])
    r = r"(?<![a-z])(face|mouth|boca|cara|eye|ojo|pupil|iris|brow|ceja|lash|teeth|diente|tongue|lengua)"
    return bool(re.search(r, t, re.I)) and not es_pelo(o.name) and not any(q and es_pelo(q.name) for q in o.data.materials)


def nube(L, paso=None, tope=400000, pelo=True, fuera=None):
    """puntos repartidos por la superficie de las mallas (coordenadas del mundo)"""
    T = []
    k0_ = 0
    for o in L:
        me = o.data
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        M = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        t = t.reshape(-1, 3)
        fu_ = None if fuera is None else fuera[k0_ : k0_ + len(v)]
        k0_ += len(v)
        if not pelo:
            if es_pelo(o.name) and len(L) > 1:
                continue
            q = [i for i, m in enumerate(me.materials) if m and es_pelo(m.name)]
            if q:
                k = np.empty(len(t), np.int32)
                me.loop_triangles.foreach_get("material_index", k)
                t = t[~np.isin(k, q)]
        if fu_ is not None:
            t = t[~fu_[t].all(1)]
        if len(t):
            T.append(v[t])
    T = np.concatenate(T)
    ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    n = int(min(tope, max(40000, ar.sum() / paso**2 * 6 if paso else 0)))
    rg = np.random.default_rng(1)
    i = rg.choice(len(T), n, p=ar / ar.sum())
    a, b = rg.random((2, n, 1))
    q = a + b > 1
    a[q] = 1 - a[q]
    b[q] = 1 - b[q]
    t = T[i]
    return np.concatenate([t[:, 0] + (t[:, 1] - t[:, 0]) * a + (t[:, 2] - t[:, 0]) * b, T.reshape(-1, 3)])


def orientar(P):
    """angulo para que mire a -Y: el cuerpo es simetrico de izquierda a derecha y los pies apuntan al frente"""
    H = np.ptp(P[:, 2])
    z0 = P[:, 2].min()
    rg = np.random.default_rng(2)
    A = P[rg.choice(len(P), 1500)]
    B = P[rg.choice(len(P), 6000)]
    pie = P[P[:, 2] < z0 + 0.08 * H]

    def error(ax):
        e = []
        for c in ((P[:, ax].min() + P[:, ax].max()) / 2, (pie[:, ax].min() + pie[:, ax].max()) / 2, np.median(P[:, ax])):
            M = A.copy()
            M[:, ax] = 2 * c - M[:, ax]
            e.append(np.mean([np.sqrt(((B - x) ** 2).sum(1).min()) for x in M]))
        return min(e)

    ex, ey = error(0), error(1)
    g = 0.0
    if ey < 0.62 * ex:
        g = math.pi / 2
    Q = P @ np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]).T
    a = Q[Q[:, 2] < z0 + 0.045 * H][:, 1]
    b = Q[(Q[:, 2] > z0 + 0.1 * H) & (Q[:, 2] < z0 + 0.16 * H)]
    b = b[np.abs(b[:, 0] - np.median(Q[:, 0])) < 0.2 * H][:, 1]
    if len(a) > 9 and len(b) > 9:
        at, ad = np.percentile(b, 5) - np.percentile(a, 1), np.percentile(a, 99) - np.percentile(
            b, 95
        )  # cuanto sale el pie hacia -Y y hacia +Y
        if ad > at + 0.03 * H:
            g += math.pi
    return g


def brazos_geo(Z, x0):
    """brazos en cualquier pose: camina por la superficie desde el pecho hasta la punta de la mano"""
    import heapq

    P = Z["pu"] - [x0, 0, Z["z0"]]
    H, m, ev, isla = Z["H"], Z["m"], Z["ev"], Z["isla"]
    N = [[] for _ in range(m)]
    for a, b in ev:
        w = float(np.linalg.norm(P[a] - P[b]))
        N[a].append((b, w))
        N[b].append((a, w))
    yb = P[(P[:, 2] < 0.2 * H) & (P[:, 2] > 0.1 * H)][:, 1]
    yb = np.median(yb) if len(yb) else 0.0
    ok = ~Z["pelo"]
    se = int(np.argmin(np.linalg.norm((P - [0, yb, 0.5 * H]) * [1, 1, 1.5], axis=1) + (~ok) * 9 * H))
    # las piezas sueltas se unen cada una por su punto mas cercano, sin atajos
    ce_ = np.bincount(isla, P[:, 0], m) / np.maximum(np.bincount(isla, minlength=m), 1)
    la = np.where(np.abs(ce_[isla]) > 0.04 * H, np.sign(ce_[isla]), 0)  # de que lado esta cada pieza
    fu = np.flatnonzero(isla != isla[se])
    nue = np.flatnonzero(isla == isla[se])
    dm = np.full(m, np.inf)
    de = np.zeros(m, int)
    X = []
    while len(fu):
        for k in range(0, len(nue), 400):
            q = nue[k : k + 400]
            e = np.linalg.norm(P[fu][:, None] - P[q][None], axis=2) + (la[fu][:, None] * la[q][None] < 0) * 5 * H
            i = e.argmin(1)
            e = e[np.arange(len(fu)), i]
            b = e < dm[fu]
            dm[fu[b]] = e[b]
            de[fu[b]] = q[i[b]]
        v = fu[np.argmin(dm[fu])]
        a = de[v]
        N[a].append((v, dm[v]))
        N[v].append((a, dm[v]))
        X.append((a, v))
        nue = fu[isla[fu] == isla[v]]
        fu = fu[isla[fu] != isla[v]]
    d = np.full(m, np.inf)
    pr = np.full(m, -1)
    d[se] = 0
    Q = [(0.0, se)]
    while Q:
        x, a = heapq.heappop(Q)
        if x > d[a]:
            continue
        for b, w in N[a]:
            if x + w < d[b]:
                d[b] = x + w
                pr[b] = a
                heapq.heappush(Q, (x + w, b))
    ed = np.vstack([ev, np.array(X, int).reshape(-1, 2)])
    R = []
    for s in (1, -1):
        c = ok & (P[:, 0] * s > 0.09 * H) & (P[:, 2] > 0.13 * H) & (P[:, 2] < 0.7 * H)
        if not c.any():
            return None
        t = int(np.argmax(np.where(c, d - 2.5 * np.maximum(0, P[:, 1] - yb - 0.03 * H), -9e9)))
        ca = [t]
        while pr[ca[-1]] >= 0:
            ca.append(pr[ca[-1]])
        ca = np.array(ca)
        C = []
        for D in np.arange(d[t] - 0.006 * H, 0.02 * H, -0.012 * H):
            o = P[ca]
            pp = np.array([np.interp(D, d[ca][::-1], o[::-1, i]) for i in range(3)])
            a, b = ed[:, 0], ed[:, 1]
            q = ((d[a] - D) * (d[b] - D) <= 0) & (np.abs(d[a] - d[b]) > 1e-9) & ok[a] & ok[b]
            a, b = a[q], b[q]
            f = ((D - d[a]) / (d[b] - d[a]))[:, None]
            K = P[a] + (P[b] - P[a]) * f
            K = K[np.linalg.norm(K - pp, axis=1) < 0.13 * H]
            if len(K) < 2:
                K = np.array([pp, pp])
            C.append(np.r_[(K.min(0) + K.max(0)) / 2 * [s, 1, 1], np.linalg.norm(np.ptp(K, axis=0))])
        C = np.array(C)
        n = len(C)
        C[:, 3] = [np.median(C[max(0, i - 2) : i + 3, 3]) for i in range(n)]
        if n < 12:
            return None
        i = int(0.25 * n) + int(np.argmin(C[int(0.25 * n) : int(0.75 * n), 3]))
        mi = C[i, 3]
        g = np.flatnonzero(C[i:, 3] > max(2.2 * mi, 0.055 * H))
        hb = i + int(g[0]) if len(g) else n - 1
        g = np.flatnonzero(C[:i, 3] > max(1.7 * mi, 0.03 * H))
        mu = int(g[-1]) + 1 if len(g) else 0
        if hb < 8:
            return None
        R.append((C, hb, mu))
    a, b = R[0][1], R[1][1]
    if max(a, b) < 1.5 * min(a, b):
        R = [(C, min(max(a, b), len(C)), mu) for C, _, mu in R]  # los dos hombros a la misma altura
    return [(C[:hb][::-1], (hb - 1 - mu) / max(1, hb - 1)) for C, hb, mu in R]


def adivinar_huesos(P, ojos=(), V=None, Z=None):
    """nube de puntos de un humanoide de pie, brazos abiertos, mirando a -Y -> {hueso humano: punto}"""
    lo, hi = P.min(0), P.max(0)
    H = hi[2] - lo[2]
    P = P - [0, 0, lo[2]]
    V = np.zeros((0, 3)) if V is None else V - [0, 0, lo[2]]
    pies = P[P[:, 2] < 0.06 * H]
    x0 = (np.percentile(pies[:, 0], 1) + np.percentile(pies[:, 0], 99)) / 2
    P = P - [x0, 0, 0]
    V = V - [x0, 0, 0]
    J = {}

    def anillo(t, centro, ancho):  # los codos y rodillas tienen mas anillos de malla: busca donde se juntan
        t = t[(t > centro - 2 * ancho) & (t < centro + 2 * ancho)]
        if len(t) < 8:
            return centro
        g = np.linspace(centro - 1.5 * ancho, centro + 1.5 * ancho, 61)
        d = np.exp(-(((g[:, None] - t[None]) / (0.35 * ancho)) ** 2)).sum(1)
        return float(g[np.argmax(d * np.exp(-(((g - centro) / ancho) ** 2) / 2))])

    def grupos(v, hueco):  # separa valores en grupos con aire en medio
        o = np.sort(v)
        c = np.flatnonzero(np.diff(o) > hueco)
        return list(zip(o[np.r_[0, c + 1]], o[np.r_[c, len(o) - 1]]))

    # --- brazos: de la punta de la mano hacia adentro, mientras la rebanada sea delgada
    dx = 0.008 * H
    B = []
    for s in (1, -1):
        X = P[:, 0] * s
        punta = X.max()
        C = []
        z = None
        x = punta - dx
        g0 = None
        while x > 0.03 * H:
            q = P[np.abs(X - x) < dx]
            if len(q) > 4:
                G = grupos(q[:, 2], 0.012 * H)
                g = (
                    max(G, key=lambda k: ((q[:, 2] >= k[0]) & (q[:, 2] <= k[1])).sum())
                    if z is None
                    else min(G, key=lambda k: max(k[0] - z, z - k[1], 0) + 0.2 * abs((k[0] + k[1]) / 2 - z))
                )
                m = q[(q[:, 2] >= g[0]) & (q[:, 2] <= g[1])]
                an = g[1] - g[0]
                if len(C) > 8:
                    med = np.median([c[3] for c in C[len(C) // 3 :]])
                    if an > max(1.9 * med, 0.05 * H) and x < 0.62 * punta:
                        break
                z = (g[0] + g[1]) / 2
                C.append((x, (m[:, 1].min() + m[:, 1].max()) / 2, z, an))
            x -= dx
        B.append(np.array(C)[::-1].reshape(-1, 4))  # del hombro a la punta
    mun = [0.73, 0.73]
    geo = False

    def bien(B):
        if min(map(len, B)) < 8:
            return False
        v = [C[-1, :3] - C[0, :3] for C in B]
        return (
            min(map(np.linalg.norm, v)) > 0.17 * H
            and all(x[0] > 0.62 * np.linalg.norm(x) for x in v)
            and np.linalg.norm(B[0][0, :3] - B[1][0, :3]) < 0.08 * H
            and np.linalg.norm(B[0][-1, :3] - B[1][-1, :3]) < 0.16 * H
        )

    if not bien(B):
        G_ = brazos_geo(Z, x0) if Z else None
        if not G_ or min(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1).sum() for c, _ in G_) < 0.12 * H:
            raise Aviso(traduce("No encuentro los brazos. Ayuda que estén separados del cuerpo, en T o en A"))
        geo = True
        B = [c for c, _ in G_]
        mun = [t if 0.4 < t < 0.85 else 0.73 for _, t in G_]
        mun = [np.mean(mun)] * 2
        print("BRAZOS por la superficie, muneca en %.2f" % mun[0])
        for s, C in ((1, B[0]), (-1, B[1])):  # las manos junto a las piernas no deben estorbar
            c = C[int(len(C) * 0.15) :]
            k = np.zeros(len(P), bool)
            for q in c:
                k |= np.linalg.norm(P * [s, 1, 1] - q[:3], axis=1) < max(0.03 * H, 0.75 * q[3])
            P = P[~k]
            cen = None
    xs = (B[0][0, 0] + B[1][0, 0]) / 2
    largo = [np.linalg.norm(np.diff(C[::4, :3], axis=0), axis=1).sum() for C in B]
    largo = (
        [1, 1] if max(largo) > 1.25 * min(largo) else [np.mean(largo) / x for x in largo]
    )  # una mano cerrada no acorta el brazo
    curva = {}
    for s, C, l, fa, mu in ((1, B[0], "left", largo[0], mun[0]), (-1, B[1], "right", largo[1], mun[1])):
        c = C[:, :3]
        k = max(3, len(c) // 12)
        suave = np.array([c[max(0, i - k) : i + k + 1].mean(0) for i in range(len(c))])
        suave[0] = c[:k].mean(0)
        curva[l] = suave * [s, 1, 1]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(suave, axis=0), axis=1))]
        en = lambda t: np.array([np.interp(t * d[-1] * fa, d, suave[:, i]) for i in range(3)])
        q = max(1, int(len(suave) * 0.2))
        u = suave[0] - suave[q]
        J[l + "UpperArm"] = (suave[0] + u / max(np.linalg.norm(u), 1e-9) * (0 if geo else min(0.033 * H, 0.35 * xs))) * [
            s,
            1,
            1,
        ]  # la articulacion esta un poco dentro del torso
        v = V[V[:, 0] * s > 0] * [s, 1, 1]
        codo = mu * 0.52
        if len(v):
            e = ((v[:, None] - suave[None]) ** 2).sum(2)
            i = e.argmin(1)
            b = np.sqrt(e.min(1)) < 0.06 * H
            codo = anillo(d[i[b]] / (d[-1] * fa), mu * 0.5, 0.07)
        for h, t in (("LowerArm", codo), ("Hand", mu), ("_dedos", 0.97)):
            J[l + h] = en(t) * [s, 1, 1]
    if not geo:  # hombros: iguales de los dos lados, a la altura del brazo y sobre el costado del torso
        ka = ("UpperArm", "LowerArm", "Hand", "_dedos")
        es_ = np.array([-1, 1, 1])
        if max(np.linalg.norm(J["left" + k] - J["right" + k] * es_) for k in ka) < 0.05 * H:
            for k in ka:
                q = (J["left" + k] + J["right" + k] * es_) / 2
                J["left" + k] = q
                J["right" + k] = q * es_
        AN = []
        for l, s in (("left", 1), ("right", -1)):
            u = J[l + "UpperArm"]
            q = np.sort(P[(np.abs(P[:, 2] - (u[2] - 0.1 * H)) < 0.012 * H) & (P[:, 0] * s > 0)][:, 0] * s)
            g = np.flatnonzero(np.diff(q) > 0.025 * H)
            AN.append(float(q[g[0]] if len(g) else q[-1]) if len(q) > 10 else 0)
        an = min(AN) if min(AN) > 0 else 0
        for l, s in (("left", 1), ("right", -1)):
            u, c, m_ = (J[l + k] for k in ka[:3])
            v = m_ - c
            enA = abs(v[2]) > 0.2 * abs(v[0])
            x = u[0] * s
            if an and x > 1.04 * an:
                x = max(an, 0.72 * x)
            if Z:  # hombreras sueltas: la articulacion va dentro de la hombrera, no bajo el pecho
                P_ = Z["pu"] - [x0, 0, Z["z0"]]
                for c_ in np.unique(Z["isla"]):
                    j_ = np.flatnonzero(Z["isla"] == c_)
                    q = P_[j_] * [s, 1, 1]
                    lo_, hi_ = q.min(0), q.max(0)
                    d_ = hi_ - lo_
                    if (
                        len(j_) < 20
                        or Z["pelo"][j_].any()
                        or lo_[0] < 0.35 * (an or x)
                        or not 0.05 * H < d_[0] < 0.14 * H
                        or d_[2] < 0.07 * H
                        or d_[1] < 0.07 * H
                        or hi_[0] > c[0] * s - 0.02 * H
                    ):
                        continue
                    if (
                        lo_[0] < (an or x) + 0.05 * H
                        and lo_[2] < u[2] < hi_[2]
                        and lo_[1] < u[1] < hi_[1]
                        and any(
                            abs((P_[k_] * [-s, 1, 1]).min(0) - lo_).max() < 0.01 * H
                            for k_ in [np.flatnonzero(Z["isla"] == e_) for e_ in np.unique(Z["isla"])]
                            if len(k_) == len(j_)
                        )
                    ):
                        if lo_[0] + 0.2 * d_[0] > x:
                            x = lo_[0] + 0.2 * d_[0]
                            print("HOMBRERA", l)
            li = c[2] + (x * s - c[0]) * v[2] / v[0]
            z = max(u[2], min(li, u[2] + 0.03 * H))
            if enA:
                z = li if x < u[0] * s - 1e-9 and li > u[2] else u[2]  # brazos en A: la articulacion sube por la linea del brazo
            if enA and x > 0.115 * H:  # el pecho o la ropa engordan el torso: ningun hombro queda tan afuera
                # entra por la linea del brazo hasta que mide lo normal: del hombro a la muneca, 28% de la altura
                li = lambda x: c[2] + (x * s - c[0]) * v[2] / v[0]
                x = min(
                    np.linspace(0.066, 0.106, 41) * H, key=lambda x: abs(np.linalg.norm(m_ - [x * s, u[1], li(x)]) - 0.283 * H)
                )
                li = li(x)
                arr = P[(np.abs(P[:, 0] * s - x) < 0.01 * H) & (P[:, 2] < li + 0.06 * H)][:, 2]
                z = min(li, arr.max() - 0.024 * H) if len(arr) else li
            print("HOMBRO", l, "x %.3f->%.3f z %.3f->%.3f torso %.3f" % (u[0] * s, x, u[2], z, an))
            J[l + "UpperArm"] = np.array([x * s, u[1], z])
        PR_ = [
            np.linalg.norm(J[l + "LowerArm"] - J[l + "UpperArm"])
            / (np.linalg.norm(J[l + "LowerArm"] - J[l + "UpperArm"]) + np.linalg.norm(J[l + "Hand"] - J[l + "LowerArm"]))
            for l in ("left", "right")
        ]
        if not 0.4 < np.mean(PR_) < 0.63:  # un puno o un guante no es el codo: a su proporcion, sobre el eje del brazo
            print("CODO corregido %.2f" % np.mean(PR_))
            for l in ("left", "right"):
                q = curva[l]
                a_ = np.linalg.norm(q - J[l + "UpperArm"], axis=1)
                b_ = np.linalg.norm(q - J[l + "Hand"], axis=1)
                en_ = np.linalg.norm(J[l + "Hand"] - J[l + "UpperArm"])
                J[l + "LowerArm"] = q[int(np.argmin(np.abs(a_ / (a_ + b_) - 0.54) + 9 * (a_ + b_ > 1.25 * en_)))].copy()
    zs = (J["leftUpperArm"][2] + J["rightUpperArm"][2]) / 2
    # --- piernas: hasta donde hay aire entre las dos
    ent = None
    cen = P[np.abs(P[:, 0]) < 0.6 * xs + 0.05 * H]

    def aire(z):  # ancho del hueco mas cercano al centro
        q = np.sort(cen[np.abs(cen[:, 2] - z) < 0.006 * H][:, 0])
        q = q[np.abs(q) < 0.2 * H]
        if len(q) < 20:
            return 0
        k = np.flatnonzero((np.diff(q) > 0.0045 * H) & (np.abs(q[:-1] + q[1:]) / 2 < 0.025 * H))
        return max(np.diff(q)[k], default=0)

    libre = [z for z in np.arange(0.08, 0.62, 0.01) * H if aire(z) > 0]
    if len(libre) > 6:
        ent = libre[0]
        for z in libre:
            if z - ent < 0.08 * H:
                ent = z
    if ent is None or not 0.2 * H < ent < zs - 0.12 * H:
        ent = 0.47 * zs / 0.82
        avisar(traduce("No distingo las dos piernas (¿falda?): puse la cadera por proporción, revísala"))
    pie = max(P[(P[:, 2] < 0.03 * H)][:, 1].max() - P[(P[:, 2] < 0.03 * H)][:, 1].min(), 1e-6)
    tob = 0.09 * H
    for z in np.arange(0.02, 0.14, 0.005) * H:
        q = P[(np.abs(P[:, 2] - z) < 0.005 * H) & (np.abs(P[:, 0]) < 0.3 * H)]
        if len(q) > 8 and np.ptp(q[:, 1]) < 0.72 * pie:
            tob = z
            break
    tob = max(tob, 0.035 * H)
    zh = min(ent + 0.045 * H, (ent + zs) / 2)
    med = lambda s, z, e=0.02: (
        lambda q: (
            np.array([np.percentile(q[:, 0], [4, 96]).mean(), np.percentile(q[:, 1], [4, 96]).mean(), z]) if len(q) > 5 else None
        )
    )(P[(np.abs(P[:, 2] - z) < e * H) & (P[:, 0] * s > 0) & (P[:, 0] * s < max(xs * 1.6, 0.2 * H))])
    for s, l in ((1, "left"), (-1, "right")):
        a, k, m = med(s, tob), med(s, (ent + tob) / 2), med(s, ent * 0.93)
        m = m if m is not None else np.array([s * 0.06 * H, 0, 0])
        a = a if a is not None else m * 1.0
        k = k if k is not None else (a + m) / 2
        v = V[(V[:, 0] * s > 0) & (V[:, 0] * s < max(xs * 1.6, 0.2 * H))]
        zr = anillo(v[:, 2], (zh + tob) / 2, 0.05 * H)
        k = np.array([np.interp(zr, [tob, k[2], m[2]], [a[i], k[i], m[i]]) for i in (0, 1)] + [zr]) if len(v) else k
        J[l + "UpperLeg"] = np.array([m[0] * 0.92, m[1], zh])
        J[l + "LowerLeg"] = np.array([k[0], k[1], k[2]])
        J[l + "Foot"] = np.array([a[0], a[1], tob])
        q = P[(P[:, 2] < 0.05 * H) & (P[:, 0] * s > 0) & (P[:, 0] * s < 0.3 * H)]
        f = q[:, 1].min()
        J[l + "Toes"] = np.array([a[0], a[1] + (f - a[1]) * 0.6, 0.02 * H])
        J["_punta" + l] = np.array([a[0], f, 0.02 * H])
    if (J["_puntaleft"][1] + J["_puntaright"][1]) / 2 - J["leftFoot"][1] > -0.01 * H:
        avisar(traduce("No estoy seguro de que mire al frente (vista Front de Blender)"))
    # --- cuello: el frente del perfil se mete en el cuello y vuelve a salir en la barbilla
    zz = np.arange(zs, zs + 0.4 * (H - zs), 0.006 * H)
    fr = []
    for z in zz:
        q = P[(np.abs(P[:, 2] - z) < 0.006 * H) & (np.abs(P[:, 0]) < 0.018 * H)]
        fr.append(q[:, 1].min() if len(q) else np.nan)
    fr = np.array(fr)
    cue = zs + 0.12 * (H - zs)
    bar = zs + 0.22 * (H - zs)
    if np.isfinite(fr).sum() > 4:
        fr = np.interp(zz, zz[np.isfinite(fr)], fr[np.isfinite(fr)])
        i = int(np.argmax(fr))
        y = fr[i:].min()
        if fr[i] - y > 0.012 * H:
            k = i + int(np.flatnonzero(fr[i:] < fr[i] - 0.5 * (fr[i] - y))[0])
            cue = zz[i]
            bar = zz[k]
    y = lambda z: (lambda q: np.percentile(q[:, 1], [6, 94]).mean() if len(q) > 5 else 0.0)(
        P[(np.abs(P[:, 2] - z) < 0.015 * H) & (np.abs(P[:, 0]) < xs * 0.9)]
    )
    yh = y(zh)
    yt = (J["leftUpperArm"][1] + J["rightUpperArm"][1]) / 2
    zc = min(zs + 0.02 * H, cue)
    J["hips"] = np.array([0, yh, zh + 0.02 * H])
    for h, t in (("spine", 0.25), ("chest", 0.5), ("upperChest", 0.75)):
        z = J["hips"][2] + (zc - J["hips"][2]) * t
        J[h] = np.array([0, yh + (yt - yh) * t, z])
    J["neck"] = np.array([0, yt, zc])
    J["head"] = np.array([0, yt, max(bar, zc + 0.02 * H)])
    J["_coronilla"] = np.array([0, yt, J["head"][2] + (H - J["head"][2]) * 0.75])
    for l, s in (("left", 1), ("right", -1)):
        u = J[l + "UpperArm"]
        J[l + "Shoulder"] = np.array([u[0] * 0.3, yt, u[2] + (zc - u[2]) * 0.5])
    for l, c in ojos:
        J[l + "Eye"] = np.asarray(c) - [x0, 0, lo[2]]
    return {k: v + [x0, 0, lo[2]] for k, v in J.items()}


NOM = {"hips": "Hips", "spine": "Spine", "chest": "Chest", "upperChest": "UpperChest", "neck": "Neck", "head": "Head"}
for _l, _k in (("left", ".L"), ("right", ".R")):
    NOM.update({_l + k: k + _k for k in LADO})


def poner_esqueleto(J, nombre):
    from mathutils import Vector

    ad = bpy.data.armatures.new("Armature")
    a = bpy.data.objects.new(nombre, ad)
    bpy.context.collection.objects.link(a)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = a
    a.select_set(True)
    a.show_in_front = True
    bpy.ops.object.mode_set(mode="EDIT")
    E = {}
    H = np.ptp([v[2] for v in J.values()])
    sig = {"hips": "spine", "spine": "chest", "chest": "upperChest", "upperChest": "neck", "neck": "head", "head": "_coronilla"}
    for l in ("left", "right"):
        sig.update(
            {
                l + "Shoulder": l + "UpperArm",
                l + "UpperArm": l + "LowerArm",
                l + "LowerArm": l + "Hand",
                l + "Hand": l + "_dedos",
                l + "UpperLeg": l + "LowerLeg",
                l + "LowerLeg": l + "Foot",
                l + "Foot": l + "Toes",
                l + "Toes": "_punta" + l,
            }
        )
    for h in NOM:
        if h not in J:
            continue
        b = ad.edit_bones.new(NOM[h])
        b.head = Vector(J[h])
        t = J[sig[h]] if h in sig else J[h] + [0, -0.03 * H, 0]
        b.tail = Vector(t if np.linalg.norm(t - J[h]) > 1e-4 * H else J[h] + [0, 0, 0.03 * H])
        E[h] = b
    for h, b in E.items():
        if h != "hips":
            b.parent = E[next(x for x in PADRE_H[h] if x in E)]
    bpy.ops.object.mode_set(mode="OBJECT")
    return a


COLA = r"(?<!pony)(?<!twin)(?<!coat)(?<!cock)(?<!de)(?<!pig)(?<!hair)tail(?!or)|(?<![a-z])cola(?![a-z])|shippo|sippo|尻尾|しっぽ"


def recorrer(pu, ve, ini, den=None):
    """distancia andando por la superficie desde unos puntos"""
    import heapq

    D = {int(i): 0.0 for i in ini}
    Q = [(0.0, i) for i in D]
    while Q:
        d, i = heapq.heappop(Q)
        if d > D[i]:
            continue
        for k in ve.get(i, ()):
            if den is not None and not den[k]:
                continue
            e = d + float(np.linalg.norm(pu[k] - pu[i]))
            if e < D.get(k, 1e9):
                D[k] = e
                heapq.heappush(Q, (e, k))
    return D


def buscar_colas(pu, ev, isla, pelo, hint, H, z0, x0):
    """colas: una pieza larga que nace en la cadera, por detras, y se aleja del cuerpo. Suelta o pegada a la piel"""
    R = []
    to = pu[(np.abs(pu[:, 0] - x0) < 0.09 * H) & (np.abs(pu[:, 2] - z0 - 0.66 * H) < 0.08 * H) & ~pelo & ~hint]
    if len(to) < 8:
        return R
    yt = (np.percentile(to[:, 1], 5) + np.percentile(to[:, 1], 95)) / 2
    pel = np.array([x0, yt + 0.05 * H, z0 + 0.52 * H])
    ve = {}

    def medir_cola(j, lim, nom):
        """j: puntos de la candidata -> linea central desde la cadera hasta la punta"""
        den = np.zeros(len(pu), bool)
        den[j] = True
        k = j[np.argsort(np.linalg.norm(pu[j] - pel, axis=1))[: max(3, len(j) // 60)]]
        e0 = recorrer(pu, ve, k[:1], den)
        # el borde de la base: la punta contraria a lo mas lejano
        f_ = max(e0, key=e0.get)
        e1 = recorrer(pu, ve, [f_], den)
        lar = max(e1.values())
        if len(e1) < 0.6 * len(j) or lar < 0.16 * H:
            return None
        ids = np.array(list(e1))
        t = lar - np.array([e1[i] for i in ids])  # 0 en la base, lar en la punta
        n = int(np.clip(round(lar / (0.09 * H)), 3, 9))
        B = np.linspace(0, lar, 2 * n + 1)
        CE, G = [], []
        for x in B:
            q = pu[ids[np.abs(t - x) < 0.6 * lar / (2 * n)]]
            if len(q) < 3:
                return None
            CE.append((q.min(0) + q.max(0)) / 2)
            e_ = np.linalg.eigvalsh(np.cov((q - q.mean(0)).T))
            G.append(3.5 * math.sqrt(max(e_[1], 0)))
        CE, G = np.array(CE), np.array(G)
        lc = np.linalg.norm(np.diff(CE, axis=0), axis=1).sum()
        a = CE[0] - [x0, 0, z0]
        nace = abs(a[0]) < 0.09 * H and 0.36 * H < a[2] < 0.68 * H and CE[0][1] > yt - 0.02 * H
        sale = np.max(CE[:, 1]) - yt > 0.2 * H or np.max(np.abs(CE[:, 0] - x0)) > 0.24 * H
        fina = lc > (2.2 if nom else 3.2) * np.median(G) and np.median(G) < 0.2 * H
        print("COLA?", len(j), "largo %.2f grosor %.2f" % (lc / H, np.median(G) / H), "nace", nace, "sale", sale, "fina", fina)
        if not (nace and fina and (sale or nom)):
            return None
        li = np.stack([np.interp(np.linspace(0, lar, n + 1), B, CE[:, i]) for i in range(3)], 1)
        T = np.full(len(pu), -1.0)
        T[ids] = t / lar * n
        return dict(idx=ids, linea=li, t=T[ids])

    atras = ~pelo & (pu[:, 1] > yt + 0.13 * H)
    for c in np.unique(isla[hint | atras]):
        j = np.flatnonzero(isla == c)
        if len(j) < 12 or pelo[j].mean() > 0.5 or len(j) > 60000:
            continue
        nom = hint[j].mean() > 0.5
        for a, b in ev[isla[ev[:, 0]] == c].tolist():
            ve.setdefault(a, set()).add(b)
            ve.setdefault(b, set()).add(a)
        d = np.ptp(pu[j], axis=0)
        x = None
        if d[2] < 0.72 * H or nom:
            x = medir_cola(j, 0, nom)
        if x is None and not nom:  # cola cosida al cuerpo: lo que sobresale por detras
            den = np.zeros(len(pu), bool)
            den[j[pu[j, 1] > yt + 0.13 * H]] = True
            q = set(np.flatnonzero(den).tolist())
            while q:
                g = np.array(list(recorrer(pu, ve, [next(iter(q))], den)))
                q -= set(g.tolist())
                if len(g) > 12 and len(g) < 0.5 * len(j) and (x := medir_cola(g, 1, False)):
                    x["cosida"] = True
                    x["atras"] = yt + 0.03 * H
                    R.append(x)
            continue
        if x:
            x["cosida"] = False
            R.append(x)
    return R


def piezas(L):
    """junta todas las mallas y separa las piezas sueltas"""
    V = []
    E = []
    D = []
    PE = []
    OJ = []
    CO_ = []
    k = 0
    for o in L:
        me = o.data
        n = len(me.vertices)
        v = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", v)
        W = np.array(o.matrix_world)
        V.append(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3])
        e = np.empty(len(me.edges) * 2, np.int32)
        me.edges.foreach_get("vertices", e)
        E.append(e.reshape(-1, 2) + k)
        D.append((k, k + n))
        k += n
        q = np.full(n, es_pelo(o.name))
        hp = [i for i, m in enumerate(me.materials) if m and es_pelo(m.name)]
        if hp:
            for f in me.polygons:
                if f.material_index in hp:
                    q[list(f.vertices)] = True
        PE.append(q)
        OJ.append(np.full(n, es_ojo(o)))
        q = np.full(n, bool(re.search(COLA, o.name, re.I)))
        hp = [i for i, m in enumerate(me.materials) if m and re.search(COLA, m.name, re.I)]
        if hp:
            for f in me.polygons:
                if f.material_index in hp:
                    q[list(f.vertices)] = True
        CO_.append(q)
    V = np.concatenate(V).astype(float)
    E = np.concatenate(E)
    PE = np.concatenate(PE)
    OJ = np.concatenate(OJ)
    H = np.ptp(V[:, 2])

    def unir(m, ev):
        r_ = np.arange(m)
        while True:
            a_ = np.minimum(r_[ev[:, 0]], r_[ev[:, 1]])
            y = r_.copy()
            np.minimum.at(y, ev[:, 0], a_)
            np.minimum.at(y, ev[:, 1], a_)
            y = y[y]
            if (y == r_).all():
                return r_
            r_ = y

    # botas o perneras gemelas que se tocan en el centro: son dos piezas, aunque compartan puntos
    lad = np.zeros(len(V), np.int64)
    cr = unir(len(V), E)
    z0 = V[:, 2].min()
    pi_ = V[V[:, 2] < z0 + 0.06 * H][:, 0]
    x0 = (pi_.min() + pi_.max()) / 2
    CO = []
    for c in np.unique(cr):
        j = np.flatnonzero(cr == c)
        if len(j) >= 8 and V[j, 2].max() < z0 + 0.47 * H:
            q = V[j]
            CO.append((j, (q.min(0) + q.max(0)) / 2 - [x0, 0, 0], np.ptp(q, axis=0)))
    for a_ in CO:
        if a_[1][0] > 0.015 * H and any(
            np.linalg.norm(a_[1] * [-1, 1, 1] - b_[1]) < 0.012 * H and np.abs(a_[2] - b_[2]).max() < 0.012 * H
            for b_ in CO
            if b_[1][0] < -0.015 * H
        ):
            lad[a_[0]] = 1
            for b_ in CO:
                if np.linalg.norm(a_[1] * [-1, 1, 1] - b_[1]) < 0.012 * H:
                    lad[b_[0]] = -1
    _, u = np.unique(np.c_[np.round(V / (H * 2e-4)).astype(np.int64), lad], axis=0, return_inverse=True)
    u = u.ravel()
    m = u.max() + 1
    pu = np.zeros((m, 3))
    pu[u] = V
    la_ = np.zeros(m, np.int64)
    la_[u] = lad
    ev = u[E]
    ev = ev[ev[:, 0] != ev[:, 1]]
    r_ = unir(m, ev)
    # dos piezas grandes que solo se rozan en uno o dos puntos (el abrigo y la camisa) no son la misma
    par = np.unique(np.c_[u, cr], axis=0)
    ta = np.bincount(np.unique(cr, return_inverse=True)[1].ravel())
    ta = dict(zip(np.unique(cr).tolist(), ta.tolist()))
    qui = {}
    for k_, c in par.tolist():
        qui.setdefault(k_, []).append(c)
    roce = {}
    for cs in qui.values():
        for i, x in enumerate(cs):
            for y in cs[:i]:
                roce[(y, x)] = roce.get((y, x), 0) + 1
    if any(n < 3 and min(ta[x], ta[y]) >= 100 for (x, y), n in roce.items()):
        jefe = {c: c for c in ta}

        def raiz(c):
            while jefe[c] != c:
                jefe[c] = jefe[jefe[c]]
                c = jefe[c]
            return c

        for (x, y), n in roce.items():
            if n >= 3 or min(ta[x], ta[y]) < 100:
                jefe[raiz(x)] = raiz(y)
        r_ = np.zeros(m, np.int64)
        for k_, cs in qui.items():
            r_[k_] = raiz(cs[0])
    pe = np.zeros(m)
    np.add.at(pe, u, PE)
    oj = np.zeros(m)
    np.add.at(oj, u, OJ)
    cu = np.bincount(u, minlength=m)
    pel = pe > 0.5 * cu
    ci = np.zeros(m)
    np.add.at(ci, u, np.concatenate(CO_))
    colas = buscar_colas(pu, ev, r_, pel, ci > 0.5 * cu, H, z0, x0)
    cola = np.zeros(m, bool)
    for t in colas:
        cola[t["idx"]] = True
    capa = np.zeros(m, bool)
    for c in np.unique(r_):  # capas: una tela grande que cuelga por detras del cuerpo
        j = np.flatnonzero(r_ == c)
        if len(j) < 12 or pel[j].mean() > 0.5 or cola[j].mean() > 0.5:
            continue
        q = pu[j]
        d = np.ptp(q, axis=0)
        ot = pu[(r_ != c) & ~pel]
        if d[2] < 0.28 * H or d[0] < 0.16 * H or q[:, 0].min() > x0 - 0.05 * H or q[:, 0].max() < x0 + 0.05 * H or len(ot) < 50:
            continue
        zs_ = np.linspace(q[:, 2].min() + 0.08 * d[2], q[:, 2].min() + 0.75 * d[2], 8)
        ok_ = 0
        for z in zs_:
            a_ = q[(np.abs(q[:, 2] - z) < 0.04 * H) & (np.abs(q[:, 0] - x0) < 0.12 * H)]
            b_ = ot[(np.abs(ot[:, 2] - z) < 0.04 * H) & (np.abs(ot[:, 0] - x0) < 0.12 * H)]
            ok_ += len(a_) > 0 and len(b_) > 0 and np.percentile(a_[:, 1], 15) > np.median(b_[:, 1]) + 0.02 * H
        if ok_ >= 6:
            capa[j] = True
    return dict(
        V=V,
        D=D,
        u=u,
        m=m,
        pu=pu,
        ev=ev,
        isla=r_,
        lado=la_,
        capa=capa,
        cola=cola,
        colas=colas,
        pelo=pel,
        ojo=oj > 0.5 * cu,
        H=H,
        z0=V[:, 2].min(),
    )


def centro_x(Z):
    q = Z["pu"][Z["pu"][:, 2] < Z["z0"] + 0.06 * Z["H"]][:, 0]
    return (q.min() + q.max()) / 2


def buscar_ojos(Z):
    """{lado: puntos}. Por nombre del objeto o, si todo es una sola malla, por forma: dos piezas gemelas al frente de la cara"""
    P, H, x0 = Z["pu"], Z["H"], centro_x(Z)
    R = {}
    if Z["ojo"].any():
        for l, s in (("left", 1), ("right", -1)):
            q = np.flatnonzero(Z["ojo"] & ((P[:, 0] - x0) * s > 0))
            R[l] = q
        if min(map(len, R.values())) > 3:
            caja = lambda j: (P[j].min(0) + P[j].max(0)) / 2 - [x0, 0, 0]
            if np.linalg.norm(caja(R["left"]) * [-1, 1, 1] - caja(R["right"])) < 0.012 * H:
                return R
            # algo de un solo lado (una curita, un parche) corre el centro: quedan solo las piezas con gemela
            G = {
                l: [(caja(j), np.ptp(P[j], axis=0), j) for c in np.unique(Z["isla"][q]) for j in [q[Z["isla"][q] == c]]]
                for l, q in R.items()
            }
            T = {"left": [], "right": []}
            for a in G["left"]:
                for b in G["right"]:
                    if np.linalg.norm(a[0] * [-1, 1, 1] - b[0]) < 0.012 * H and np.abs(a[1] - b[1]).max() < 0.012 * H:
                        T["left"].append(a[2])
                        T["right"].append(b[2])
            if T["left"]:  # la gemela mas grande y lo que tenga encima
                k = max(range(len(T["left"])), key=lambda i: np.prod(np.sort(np.ptp(P[T["left"][i]], axis=0))[1:]))
                lo, hi = P[T["left"][k]].min(0) - 0.01 * H, P[T["left"][k]].max(0) + 0.01 * H
                si = [i for i, j in enumerate(T["left"]) if (P[j].mean(0) > lo).all() and (P[j].mean(0) < hi).all()]
                T = {l: [v[i] for i in si] for l, v in T.items()}
                return {l: np.unique(np.concatenate(v)) for l, v in T.items()}
    C = []
    for c in np.unique(Z["isla"]):
        j = np.flatnonzero(Z["isla"] == c)
        if not 6 <= len(j) <= 1500 or Z["pelo"][j].mean() > 0.5:
            continue
        q = P[j]
        d = np.ptp(q, axis=0)
        ce = (q.min(0) + q.max(0)) / 2
        if (
            0.008 * H < d[0] < 0.09 * H
            and 0.55 < d[2] / d[0] < 2.9
            and ce[2] > Z.get("zcab", Z["z0"] + 0.5 * H)
            and 0.008 * H < abs(ce[0] - x0) < 0.075 * H
        ):
            C.append((ce, d, j))
    B = []
    for a in C:
        for b in C:
            if (
                a[0][0] > x0 > b[0][0]
                and np.linalg.norm(a[0] - x0 * np.array([1, 0, 0]) - (b[0] - x0 * np.array([1, 0, 0])) * [-1, 1, 1]) < 0.012 * H
                and np.abs(a[1] - b[1]).max() < 0.012 * H
            ):
                B.append((a, b))
    if B:
        y = min(a[0][1] for a, b in B)
        B = [x for x in B if x[0][0][1] < y + 0.03 * H]
        a, b = max(B, key=lambda x: x[0][1][0] * x[0][1][2])
        return {"left": a[2], "right": b[2]}
    return {}


def anillo_falda(q, H, suelta=False):
    """si los puntos rodean las piernas sin cruzarse por el medio, donde van las 8 tiras de la falda"""
    lo, hi = q.min(0), q.max(0)
    d = hi - lo
    b = q[q[:, 2] < lo[2] + 0.35 * d[2]]
    ce = (np.percentile(b[:, :2], 3, axis=0) + np.percentile(b[:, :2], 97, axis=0)) / 2
    if suelta:
        ce = (lo[:2] + hi[:2]) / 2
    ra = np.linalg.norm((b[:, :2] - ce) / np.maximum(np.ptp(b[:, :2], axis=0) / 2, 1e-6), axis=1)
    if (ra < 0.5).mean() > 0.12 and not suelta:
        return None  # tiene entrepierna: es un short
    m_ = (np.abs(q[:, 0] - ce[0]) < 0.3 * d[0] / 2) & (np.abs(q[:, 1] - ce[1]) < 0.45 * d[1] / 2)
    if m_.any() and q[m_, 2].min() < lo[2] + 0.15 * d[2] and not suelta:
        return None
    an = np.arctan2(q[:, 1] - ce[1], q[:, 0] - ce[0])
    if suelta and len(np.unique(np.floor((an + math.pi) / (math.pi / 6)).astype(int) % 12)) < 8:
        return None
    LI = []
    rr = np.linalg.norm(q[:, :2] - ce, axis=1)
    a_ = q[:, 2] > hi[2] - 0.35 * d[2]
    b_ = q[:, 2] < lo[2] + 0.35 * d[2]
    for i in range(8):
        t = i * math.pi / 4
        w = np.cos(an - t) > 0.85
        u_ = np.array([math.cos(t), math.sin(t)])
        r1 = np.median(rr[w & a_]) if (w & a_).any() else np.median(rr[a_])
        r2 = np.median(rr[w & b_]) if (w & b_).any() else np.median(rr[b_])
        LI.append(np.array([[*(ce + u_ * (r1 + (r2 - r1) * k)), hi[2] - d[2] * (0.12 + 0.88 * k)] for k in (0, 0.5, 1)]))
    return dict(lineas=LI, ce=ce, z=(hi[2], lo[2]))


def buscar_colgantes(Z, seg, cad, homb=1e9):
    """tiras largas que cuelgan (coletas, corbatas, listones) y faldas. seg: huesos del cuerpo; cad: altura de la cadera"""
    P, H, x0 = Z["pu"], Z["H"], centro_x(Z)
    R = []

    def dist(c):
        return min(
            np.linalg.norm(c - (p + (t - p) * min(1, max(0, float((c - p) @ (t - p) / ((t - p) @ (t - p))))))) for p, t in seg
        )

    for t in Z["colas"]:
        R.append(dict(tipo="Cola", **t))
    for c in np.unique(Z["isla"]):
        j = np.flatnonzero(Z["isla"] == c)
        if len(j) < 8 or Z["cola"][j].mean() > 0.5:
            continue
        q = P[j]
        lo, hi = q.min(0), q.max(0)
        d = hi - lo
        pel = Z["pelo"][j].mean() > 0.5
        z0 = Z["z0"]
        if Z["capa"][j].all():
            zt = hi[2] - 0.1 * d[2]
            ym = np.median(P[~Z["capa"] & ~Z["pelo"]][:, 1]) + 0.02 * H
            zz = np.linspace(lo[2], hi[2], 16)
            an = []
            cx = []
            yy = []
            for z in zz:
                k = q[(np.abs(q[:, 2] - z) < 0.045 * d[2]) & (q[:, 1] > ym)]
                k = k if len(k) > 3 else q
                an.append(max(np.ptp(k[:, 0]) / 2, 0.03 * H))
                cx.append((k[:, 0].min() + k[:, 0].max()) / 2)
                yy.append(k)
            n = 4
            nC = 5
            LI = []
            for i in range(nC):
                fr = (i + 0.5) / nC * 2 - 1
                l_ = []
                for z in np.linspace(zt, lo[2] + 0.02 * d[2], n + 1):
                    x = np.interp(z, zz, cx) + fr * np.interp(z, zz, an)
                    k = yy[int(np.argmin(np.abs(zz - z)))]
                    e = np.argsort(np.abs(k[:, 0] - x) + np.abs(k[:, 2] - z))[:8]
                    l_.append([x, k[e, 1].mean(), z])
                LI.append(np.array(l_))
            R.append(dict(tipo="Capa", idx=j, lineas=LI, zz=zz, an=np.array(an), cx=np.array(cx), ym=ym))
            continue
        if d[2] > 0.13 * H:
            zz = np.linspace(hi[2], lo[2], 9)
            CE = []
            G = []
            for a, b in zip(zz[:-1], zz[1:]):
                k = q[(q[:, 2] <= a + 0.01 * H) & (q[:, 2] >= b - 0.01 * H)]
                if len(k) > 1:
                    CE.append(np.r_[(k.min(0) + k.max(0))[:2] / 2, (a + b) / 2])
                    G.append(max(np.ptp(k[:, 0]), np.ptp(k[:, 1])))
            if len(CE) < 4:
                continue
            g = float(np.median(G))
            CE = np.array(CE)
            if d[2] > 2.6 * g and g < 0.2 * H and (pel or np.mean([dist(x) for x in CE]) > max(0.6 * g, 0.022 * H)):
                o_ = P[(Z["isla"] != c) & ~Z["pelo"]]
                if not pel and np.median([np.linalg.norm(o_ - x, axis=1).min() for x in CE]) < 0.05 * H:
                    R.append(dict(tipo="Pegada", idx=j))
                    continue  # una corbata sobre la camisa
                n = int(np.clip(round(d[2] / (0.1 * H)), 2, 7))
                z = np.linspace(hi[2], lo[2], n + 1)
                o = np.argsort(CE[:, 2])
                R.append(
                    dict(
                        tipo="Pelo" if pel else "Tira",
                        idx=j,
                        linea=np.stack([np.interp(z, CE[o, 2], CE[o, i]) for i in (0, 1)] + [z], 1),
                    )
                )
                continue
        elif (
            d[2] > 0.07 * H and not pel and lo[2] < cad + 0.02 * H and hi[2] > cad and max(d[0], d[1]) < 0.45 * d[2]
        ):  # cintas cortas de un lazo
            o_ = P[(Z["isla"] != c) & ~Z["pelo"]]
            if np.median(np.linalg.norm(q[:, None] - o_[None], axis=2).min(1)) < 0.05 * H:
                R.append(dict(tipo="Pegada", idx=j))
                continue
        h = cad - z0
        if (
            not pel
            and 0.3 * h < lo[2] - z0 < 0.98 * h
            and lo[2] < cad - 0.035 * H
            and -0.05 * H < hi[2] - cad < min(0.16 * H, 0.72 * (homb - cad))  # si llega al hombro es una chaqueta
            and d[0] > 0.15 * H
            and d[1] > 0.07 * H
            and d[2] > 0.045 * H
            and abs((lo[0] + hi[0]) / 2 - x0) < 0.05 * H
        ):
            F_ = anillo_falda(q, H)
            if F_:
                R.append(dict(tipo="Falda", idx=j, **F_))
    if not any(t["tipo"] == "Falda" for t in R):  # panos sueltos por delante y por detras: juntos hacen una falda
        h = cad - Z["z0"]
        K = []
        usa = set(int(k) for t in R for k in t["idx"][:1])
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            q = P[j]
            lo, hi = q.min(0), q.max(0)
            d = hi - lo
            if (
                len(j) < 8
                or Z["pelo"][j].mean() > 0.5
                or Z["capa"][j].all()
                or int(j[0]) in usa
                or d[2] < 0.07 * H
                or not 0.3 * h < lo[2] - Z["z0"] < 0.9 * h
                or not -0.05 * H < hi[2] - cad < min(0.16 * H, 0.72 * (homb - cad))
                or abs((lo[0] + hi[0]) / 2 - x0) > 0.03 * H
                or d[0] < 0.1 * H
                or d[1] > 0.14 * H
            ):
                continue
            K.append(j)
        if len(K) > 1:
            j = np.concatenate(K)
            q = P[j]
            F_ = anillo_falda(q, H, True)
            if F_:
                zl, zh = q[:, 2].min(), q[:, 2].max()
                for c in np.unique(Z["isla"]):  # correas que cuelgan sobre esos panos
                    e = np.flatnonzero(Z["isla"] == c)
                    if (
                        P[e, 2].min() > zl
                        and P[e, 2].max() < zh + 0.01 * H
                        and np.ptp(P[e, 2]) > 0.06 * H
                        and not np.isin(e, j).any()
                        and not Z["pelo"][e].any()
                        and not Z["capa"][e].any()
                    ):
                        j = np.r_[j, e]
                R.append(dict(tipo="Falda", idx=j, **F_))
    return R


def ojo_gira(L, u, pu, j, eje_, an_, H):
    """ensaya la mirada. Un ojo con blanco e iris en un solo dibujo solo puede girar si el iris no se dobla"""
    if an_[1] >= 0.6 * max(an_[0], an_[2]):
        return True  # es una bolita: gira entera
    z = pu[j]
    ce = (z.min(0) + z.max(0)) / 2
    ra = np.sqrt(((z[:, 0] - ce[0]) / (an_[0] / 2)) ** 2 + ((z[:, 2] - ce[2]) / (an_[2] / 2)) ** 2)
    w = np.clip((0.92 - ra) / 0.4, 0, 1)
    w = dict(zip(j.tolist(), (w * w * (3 - 2 * w)).tolist()))
    es = set(w)
    PT = []
    CO = []
    WE = []
    k = 0
    ims = {}
    for o in L:
        me = o.data
        n = len(me.vertices)
        uv = next((x for x in me.uv_layers if x.active_render), me.uv_layers[0] if me.uv_layers else None)
        if uv:
            for f in me.loop_triangles:
                v = [int(u[k + x]) for x in f.vertices]
                if not all(x in es for x in v):
                    continue
                m = o.material_slots[f.material_index].material if f.material_index < len(o.material_slots) else None
                if m is None:
                    continue
                if m.name not in ims:
                    im = mirar_material(m, False)["img"]
                    I = None
                    if im and im.size[0]:
                        I = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                        im.pixels.foreach_get(I)
                        I = I.reshape(im.size[1], im.size[0], 4)
                    ims[m.name] = I
                I = ims[m.name]
                if I is None:
                    continue
                A = pu[v]
                T = np.array([uv.uv[x].vector for x in f.loops])
                for a in np.linspace(0.08, 0.84, 6):
                    for b in np.linspace(0.08, 0.92 - a, max(1, int(6 * (1 - a)))):
                        q = np.array([a, b, 1 - a - b])
                        t = q @ T
                        PT.append(q @ A)
                        CO.append(I[int(t[1] * I.shape[0]) % I.shape[0], int(t[0] * I.shape[1]) % I.shape[1], :3])
                        WE.append(q @ [w[x] for x in v])
        k += n
    if len(PT) < 40:
        return False
    PT, CO, WE = np.array(PT), np.array(CO), np.array(WE)
    _h, sa, va = _hsv(CO)
    iris = (sa > 0.35) & (va > 0.1)
    if iris.mean() < 0.04:
        iris = (va < 0.45) & (np.sqrt(((PT[:, 0] - ce[0]) / (an_[0] / 2)) ** 2 + ((PT[:, 2] - ce[2]) / (an_[2] / 2)) ** 2) < 0.7)
    if iris.sum() < 8:
        return False
    q = PT[iris]
    an = np.percentile(q[:, 0], 95) - np.percentile(q[:, 0], 5)
    pr = np.abs(q[:, 1] - eje_[1]) * math.sin(math.radians(14)) * WE[iris]
    do = float(np.std(pr) / max(an, 1e-6))
    print("OJO ensayo: iris de %.1f mm, se dobla %.0f%%" % (an * 1000, do * 100))
    return do < 0.08


def pesar(L, a):
    """reparte pesos por distancia DENTRO del cuerpo: un pico de pelo junto al brazo no se pega al brazo"""
    M = np.array(a.matrix_world)
    TB = [b for b in a.data.bones if b.use_deform]
    B = [b for b in TB if b.get("vrm_fisica") not in TIPOS]
    nf = [b for b in TB if b.get("vrm_fisica") in TIPOS]
    hu = [AL.get(pelar(b.name)[1]) for b in B]
    ojo = [i for i, h in enumerate(hu) if h == "Eye"]
    sg = lambda b: ((M @ [*b.head_local, 1])[:3], (M @ [*b.tail_local, 1])[:3])
    seg = [sg(b) for b in B]
    Z = piezas(L)
    V, D, u, m, pu, ev, H = (Z[k] for k in ("V", "D", "u", "m", "pu", "ev", "H"))
    lo, hi = V.min(0), V.max(0)
    h = H / 76
    cv = Z["capa"][u]
    Q = nube(L, h, fuera=cv)
    org = lo - 2.5 * h
    dim = np.ceil((hi - org) / h).astype(int) + 3
    vox = lambda p: np.clip(((p - org) / h).astype(int), 1, dim - 2)
    S = np.zeros(dim, bool)
    q = vox(Q)
    S[q[:, 0], q[:, 1], q[:, 2]] = True

    def crece(X):
        Y = X.copy()
        for ax in range(3):
            Y |= np.roll(X, 1, ax) | np.roll(X, -1, ax)
        return Y

    muro = crece(S)
    F = np.zeros(dim, bool)
    F[0] = F[-1] = True
    F[:, 0] = F[:, -1] = True
    F[:, :, 0] = F[:, :, -1] = True
    for _ in range(int(dim.sum())):
        N = crece(F) & ~muro
        N |= F
        if (N == F).all():
            break
        F = N
    S |= ~crece(crece(F))
    S[0] = S[-1] = False
    S[:, 0] = S[:, -1] = False
    S[:, :, 0] = S[:, :, -1] = False
    I = np.full(dim, -1)
    W = np.argwhere(S)
    n = len(W)
    I[S] = np.arange(n)
    C = org + (W + 0.5) * h
    of = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)])
    co = np.linalg.norm(of, axis=1)
    NB = np.stack([I[W[:, 0] + x, W[:, 1] + y, W[:, 2] + z] for x, y, z in of], 1)
    NB[NB < 0] = n
    vv = vox(V)
    iv = I[vv[:, 0], vv[:, 1], vv[:, 2]]
    for i in np.flatnonzero(iv < 0):
        iv[i] = int(np.argmin(((C - V[i]) ** 2).sum(1)))
    G = np.full((len(V), len(B)), np.inf)
    for b, (p, t) in enumerate(seg):
        if b in ojo:
            continue
        x = np.linspace(0, 1, max(2, int(np.linalg.norm(t - p) / h * 1.5)))[:, None]
        d = np.full(n + 1, np.inf)
        for q in p + (t - p) * x:
            e = ((C - q) ** 2).sum(1)
            j = int(np.argmin(e))
            d[j] = min(d[j], math.sqrt(e[j]) / h)
        for _ in range(400):
            y = np.minimum(d[:n], (d[NB] + co).min(1))
            if np.abs(np.nan_to_num(y - d[:n], nan=0, posinf=1, neginf=1)).max() < 1e-6:
                break
            d[:n] = y
        G[:, b] = d[iv]
    for i in np.flatnonzero(~np.isfinite(G).any(1)):  # pieza suelta que no toca nada
        for b, (p, t) in enumerate(seg):
            if b not in ojo:
                u = min(1, max(0, float((V[i] - p) @ (t - p) / ((t - p) @ (t - p)))))
                G[i, b] = np.linalg.norm(V[i] - p - u * (t - p)) / h
    G[:, [i for i, b in enumerate(B) if AL.get(pelar(b.name)[1]) == "Shoulder"]] *= 1.35  # la clavicula no frena al brazo
    for i, b in enumerate(B):  # el brazo solo mueve lo que es brazo: ni chaleco ni puntas de pelo
        if AL.get(pelar(b.name)[1]) != "UpperArm":
            continue
        p_, t_ = seg[i]
        L_ = np.linalg.norm(t_ - p_)
        d_ = (t_ - p_) / L_
        q = (V - p_) @ d_
        ra = np.linalg.norm(V - p_ - q[:, None] * d_, axis=1)
        mio = (G.argmin(1) == i) & (q > 0.35 * L_) & (q < L_)
        R_ = np.percentile(ra[mio], 70) if mio.sum() > 5 else 0.04 * H
        f_ = np.clip((q + 0.022 * H) / (0.044 * H), 0, 1) * np.clip((2.4 * R_ - ra) / (0.9 * R_), 0, 1)
        G[:, i] /= np.maximum(f_, 1e-3) ** 0.45
    mx_ = [seg[i][0][0] for i, b in enumerate(B) if AL.get(pelar(b.name)[1]) == "UpperLeg"]
    mx_ = float(np.mean(mx_)) if mx_ else (lo[0] + hi[0]) / 2
    for i, b in enumerate(B):  # una pierna no arrastra a la otra
        if AL.get(pelar(b.name)[1]) in ("UpperLeg", "LowerLeg", "Foot", "Toes"):
            si_ = 1 if seg[i][0][0] > mx_ else -1
            f_ = np.clip(((V[:, 0] - mx_) * si_ + 0.008 * H) / (0.016 * H), 0, 1)
            f_ = np.where(Z["lado"][u] != 0, (Z["lado"][u] == si_) * 1.0, f_)
            G[:, i] /= np.maximum(f_, 1e-3) ** 0.45
    G = np.maximum(G, 0.7)
    w = (G.min(1, keepdims=True) / G) ** 5
    w[w < 0.04] = 0
    w /= w.sum(1, keepdims=True)
    cu = np.bincount(u, minlength=m)[:, None]
    wu = np.zeros((m, len(B)))
    np.add.at(wu, u, w)
    wu /= cu
    el = np.exp(-((np.linalg.norm(pu[ev[:, 0]] - pu[ev[:, 1]], axis=1) / (0.022 * H)) ** 2))[:, None]
    gr = np.ones(m)
    np.add.at(gr, ev[:, 0], el[:, 0])
    np.add.at(gr, ev[:, 1], el[:, 0])
    gr = gr[:, None]
    for _ in range(4):
        z = wu.copy()
        np.add.at(z, ev[:, 0], wu[ev[:, 1]] * el)
        np.add.at(z, ev[:, 1], wu[ev[:, 0]] * el)
        wu = 0.5 * wu + 0.5 * z / gr
        wu /= np.maximum(wu.sum(1, keepdims=True), 1e-9)
    ca = hu.index("head") if "head" in hu else None
    if ca is not None and "neck" in hu:  # de la barbilla para arriba, la cara es rigida con la cabeza
        zc, zn = seg[ca][0][2], seg[hu.index("neck")][0][2]
        an_ = max((zc - zn) * 0.35, 0.005 * H)
        k_ = np.clip((pu[:, 2] - (zc - an_)) / an_, 0, 1)
        br = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand")]
        k_[wu[:, br].sum(1) > 0.5] = 0
        wu *= (1 - k_)[:, None]
        wu[:, ca] += k_
    for c in np.unique(Z["isla"]):  # piezas pequenas y sueltas (botones, hebillas): rigidas
        j = np.flatnonzero(Z["isla"] == c)
        if np.linalg.norm(np.ptp(pu[j], axis=0)) < 0.11 * H:
            q = wu[j].mean(0)
            wu[j] = (q == q.max()) * 1.0 if q.max() > 0.55 else q

    def eje(l, ks, b1, b2):  # codo, muneca, rodilla y tobillo: manga y piel se doblan juntas
        try:
            i1, i2, i3 = [next(i for i, x in enumerate(hu) if x == k and pelar(B[i].name)[0] == l) for k in ks]
        except StopIteration:
            return
        T_ = wu[:, [i1, i2, i3]].sum(1)
        q = np.flatnonzero(T_ > 0.3)
        vale = (T_ > 0.5) & ~suel
        if len(q) < 6:
            return
        u1, u2, u3 = [(t - p) / max(np.linalg.norm(t - p), 1e-9) for p, t in (seg[i1], seg[i2], seg[i3])]
        lis = lambda x: x * x * (3 - 2 * x)

        def corte(p, a, b, an):
            n = a + b
            n /= max(np.linalg.norm(n), 1e-9)
            return lis(np.clip(((pu[q] - p) @ n) / (2 * an) + 0.5, 0, 1))

        c1 = corte(seg[i2][0], u1, u2, b1 * H)
        n_ = u1 + u2
        n_ /= max(np.linalg.norm(n_), 1e-9)
        w_ = pu[q] - seg[i2][0]
        t_ = w_ @ n_
        x_ = np.where((t_ < 0)[:, None], w_ - np.outer(w_ @ u1, u1), w_ - np.outer(w_ @ u2, u2))
        ra = np.linalg.norm(x_, axis=1)
        e1 = np.cross(n_, [0.0, 1.0, 0.0] if abs(n_[1]) < 0.8 else [1.0, 0.0, 0.0])
        e1 /= np.linalg.norm(e1)
        an = np.arctan2(x_ @ np.cross(n_, e1), x_ @ e1)
        nu = c1.copy()
        hid = np.zeros(len(q), bool)
        for i in range(len(q)):  # esta tapado por ropa? se mira hacia afuera en 5 direcciones
            if ra[i] < 1e-6:
                continue
            d0 = x_[i] / ra[i]
            eje_ = u1 if t_[i] < 0 else u2
            la_ = np.cross(eje_, d0)
            hid[i] = (
                sum(
                    tapa(q[i], d_, 0.09 * H, vale)
                    for d_ in (d0, d0 + eje_ * 0.7, d0 - eje_ * 0.7, d0 + la_ * 0.7, d0 - la_ * 0.7)
                )
                >= 4
            )
        Z["tapado"][q[hid]] = True
        for i in np.flatnonzero(hid):  # la piel de adentro se dobla como la tela que la cubre
            f = (ra > 1.05 * ra[i] + 0.001 * H) & ~hid & (np.abs(np.angle(np.exp(1j * (an - an[i])))) < 0.8)
            a_ = np.flatnonzero(f & (t_ <= t_[i]) & (t_ > t_[i] - 0.2 * H))
            b_ = np.flatnonzero(f & (t_ >= t_[i]) & (t_ < t_[i] + 0.2 * H))
            if len(a_) and len(b_):
                ta, tb = t_[a_].max(), t_[b_].min()
                ka, kb = c1[a_[t_[a_] > ta - 0.006 * H]].mean(), c1[b_[t_[b_] < tb + 0.006 * H]].mean()
                nu[i] = ka + (kb - ka) * (t_[i] - ta) / max(tb - ta, 1e-9)
        c1 = nu
        if ks[2] == "Hand":
            c2 = corte(seg[i3][0], u2, u3, b2 * H)
            w_ = pu[q] - seg[i3][0]
            ra = np.linalg.norm(w_ - np.outer(w_ @ u3, u3), axis=1)
            k = wu[q, i3] > 0.85
            R_ = np.percentile(ra[k], 75) if k.sum() > 5 else 0.04 * H
            c2 *= np.clip((2.0 * R_ - ra) / (0.5 * R_), 0, 1) if not Z["suelta_mano"][l] else 1
        else:
            c2 = wu[q, i3] / np.maximum(T_[q], 1e-9)
            c1 = np.maximum(c1, c2)
        wu[q, i1] = T_[q] * (1 - c1)
        wu[q, i2] = T_[q] * c1 * (1 - c2) if ks[2] == "Hand" else T_[q] * np.maximum(c1 - c2, 0)
        wu[q, i3] = T_[q] - wu[q, i1] - wu[q, i2]

    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    tri = []
    tmat = []
    k_ = 0
    for o in L:
        o.data.calc_loop_triangles()
        tmat += [(o.name, f.material_index) for f in o.data.loop_triangles]
        t = np.empty(len(o.data.loop_triangles) * 3, np.int32)
        o.data.loop_triangles.foreach_get("vertices", t)
        tri.append(u[t.reshape(-1, 3) + k_])
        k_ += len(o.data.vertices)
    tri = np.concatenate(tri)
    arbol = BVHTree.FromPolygons([tuple(x) for x in pu], [tuple(int(k) for k in x) for x in tri], all_triangles=True)
    Z["tapado"] = np.zeros(m, bool)
    vec = {}
    for x in tri:
        for k in x:
            vec.setdefault(int(k), set()).update(int(y) for y in x)
    colg = (
        buscar_colgantes(
            Z,
            [x for i, x in enumerate(seg) if i not in ojo],
            seg[hu.index("hips")][0][2],
            seg[hu.index("UpperArm")][0][2] if "UpperArm" in hu else 1e9,
        )
        if "hips" in hu
        else []
    )
    suel = Z["capa"] | Z["cola"]
    for t_ in colg:
        if t_["tipo"] != "Pegada":
            suel[t_["idx"]] = True

    def tapa(v_, d_, mx, vale):  # hay otra tela por fuera de este punto?
        d_ = Vector(d_).normalized()
        o_ = Vector(pu[v_]) - d_ * 0.004 * H
        mio = vec.get(int(v_), {int(v_)})
        for _ in range(6):
            c_, _n, i_, _d = arbol.ray_cast(o_, d_, mx)
            if c_ is None:
                return False
            if (
                (c_ - Vector(pu[v_])) @ d_ > -0.0003 * H  # lo que queda detras del punto no lo tapa
                and not (set(int(y) for y in tri[i_]) & mio)
                and vale[tri[i_]].all()
                and (Z["lado"][tri[i_]] * Z["lado"][v_] >= 0).all()
            ):
                return True
            o_ = c_ + d_ * 0.0004 * H
        return False

    Z["suelta_mano"] = {}
    for l in ("left", "right"):
        ih = next((i for i, x in enumerate(hu) if x == "Hand" and pelar(B[i].name)[0] == l), None)
        Z["suelta_mano"][l] = ih is not None and any(
            (wu[j, ih] > 0.5).mean() > 0.6 for j in (np.flatnonzero(Z["isla"] == c) for c in np.unique(Z["isla"])) if len(j) > 12
        )
        rig = [
            (j, wu[j].copy())
            for j in (np.flatnonzero(Z["isla"] == c) for c in np.unique(Z["isla"]))
            if wu[j].max(1).min() > 0.999 and np.linalg.norm(np.ptp(pu[j], axis=0)) < 0.11 * H
        ]
        eje(l, ("UpperArm", "LowerArm", "Hand"), 0.03, 0.018)
        eje(l, ("UpperLeg", "LowerLeg", "Foot"), 0.04, 0)
        for j, x in rig:
            wu[j] = x
        i2, i3 = [next((i for i, x in enumerate(hu) if x == k and pelar(B[i].name)[0] == l), None) for k in ("LowerArm", "Hand")]
        if i2 is not None and i3 is not None and Z["suelta_mano"][l]:
            p_, t_ = seg[i3]
            d3 = (t_ - p_) / max(np.linalg.norm(t_ - p_), 1e-9)
            d2 = (p_ - seg[i2][0]) / max(np.linalg.norm(p_ - seg[i2][0]), 1e-9)
            for c in np.unique(Z["isla"][wu[:, i2] > 0.3]):
                j = np.flatnonzero(Z["isla"] == c)
                if ((pu[j] - p_) @ d3).max() > 0.025 * H:
                    continue
                wu[j, i2] += wu[j, i3]  # mangas y punos que acaban en la muneca: no se doblan con la mano
                wu[j, i3] = 0
                if np.ptp(pu[j] @ d2) < 0.1 * H and wu[j, i2].mean() > 0.6:  # un puno es rigido, con todas sus capas
                    wu[j] = 0
                    wu[j, i2] = 1
        ix = {x: i for i, x in enumerate(hu) if pelar(B[i].name)[0] == l}
        for c in np.unique(Z["isla"]):  # zapatos y guantes que son piezas aparte: enteros con el pie y la mano
            j = np.flatnonzero(Z["isla"] == c)
            if "Hand" in ix and wu[j, ix["Hand"]].mean() > 0.6:
                wu[j] = 0
                wu[j, ix["Hand"]] = 1
            elif (
                "Foot" in ix
                and "LowerLeg" in ix
                and pu[j, 2].min() < Z["z0"] + 0.04 * H
                and pu[j, 2].max() < seg[ix["LowerLeg"]][0][2] + 0.02 * H
            ):
                a_ = wu[j, ix["Foot"]] + (wu[j, ix["Toes"]] if "Toes" in ix else 0)
                if a_.mean() > 0.4:
                    q = wu[j, ix["Toes"]].copy() if "Toes" in ix else 0
                    wu[j] = 0
                    wu[j, ix["Foot"]] = 1 - q
                    wu[j, ix.get("Toes", ix["Foot"])] += q
    if ca is not None and "neck" in hu:  # hocicos, barbas y caras sueltas: enteras con la cabeza
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            if (
                wu[np.ix_(j, [ca, hu.index("neck")])].sum(1).mean() < 0.5
                or wu[j, ca].mean() < 0.3
                or pu[j, 2].mean() < zc - 0.03 * H
            ):
                continue
            b_ = pu[j][pu[j, 2] < zc + 0.01 * H]  # si lo de abajo rodea al cuello, es cuello: ese se queda flexible
            if not len(b_) or (b_[:, 1] > seg[ca][0][1] + 0.02 * H).mean() < 0.15:
                wu[j] = 0
                wu[j, ca] = 1
    tor = [i for i, x in enumerate(hu) if x in ("hips", "spine", "chest", "upperChest")]
    for l in ("left", "right"):  # si el brazo es una pieza aparte, el torso no se estira con el
        bz = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand") and pelar(B[i].name)[0] == l]
        IS = [np.flatnonzero(Z["isla"] == c) for c in np.unique(Z["isla"])]
        ua = [i for i in bz if hu[i] == "UpperArm"]
        suelto = any(
            len(j) >= 8 and wu[np.ix_(j, ua)].sum(1).mean() > 0.25 and wu[np.ix_(j, bz)].sum(1).mean() > 0.55 for j in IS
        )
        if suelto and tor:
            for j in IS:
                if wu[np.ix_(j, tor + [i for i, k in enumerate(hu) if k in ("UpperLeg", "LowerLeg")])].sum(1).mean() > 0.45:
                    x = wu[np.ix_(j, bz)].sum(1)
                    wu[np.ix_(j, bz)] = 0
                    q = wu[np.ix_(j, tor)] + 1e-6
                    wu[np.ix_(j, tor)] += q / q.sum(1, keepdims=True) * x[:, None]
    for l in ("left", "right"):  # manga suelta (con el brazo por dentro): no tiene por que estirarse hasta el torso
        bz = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand") and pelar(B[i].name)[0] == l]
        ua = [i for i in bz if hu[i] == "UpperArm"]
        if not ua:
            continue
        IS = [
            j
            for j in (np.flatnonzero(Z["isla"] == c) for c in np.unique(Z["isla"]))
            if len(j) > 30 and wu[np.ix_(j, ua)].max() > 0.5
        ]
        for j in IS:
            x = wu[np.ix_(j, bz)].sum(1)
            if x.mean() < 0.85 or x.min() > 0.999 or wu[np.ix_(j, ua)].sum(1).mean() < 0.15:
                continue
            if any(
                k is not j
                and wu[np.ix_(k, bz)].sum(1).mean() < 0.85
                and wu[k].sum(1).any()
                and (wu[np.ix_(k, ua)].sum(1) > 0.8).sum() > 20
                for k in IS
            ):
                print("MANGA suelta", l, len(j))
                ot = [i for i in range(len(B)) if i not in bz]
                wu[np.ix_(j, ot)] = 0
                wu[j, ua[0]] += 1 - x
    br = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand")]
    if tor and br:  # cuellos de camisa, capuchas y bufandas: cruzan de lado a lado y no llegan al brazo
        lim = min(abs(seg[i][0][0] - mx_) + 0.4 * abs(seg[i][1][0] - seg[i][0][0]) for i in br if hu[i] == "UpperArm")
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            x = pu[j, 0] - mx_
            e_ = wu[np.ix_(j, br)].sum(1)
            if (
                len(j) < 6
                or Z["pelo"][j].mean() > 0.5
                or np.abs(x).max() > lim
                or x.min() > -0.03 * H
                or x.max() < 0.03 * H
                or e_.max() < 0.05
                or pu[j, 2].min() < seg[hu.index("spine") if "spine" in hu else tor[0]][0][2] - 0.01 * H
            ):
                continue
            print("CUELLO sin brazo", int(c), len(j))
            wu[np.ix_(j, br)] = 0
            q = wu[np.ix_(j, tor)]
            ic = tor[-1]
            wu[j, ic] += e_
        # lo mismo si el cuello esta soldado a la camisa: tela con otra tela por debajo, que cruza la espalda
        N_ = np.cross(pu[tri[:, 1]] - pu[tri[:, 0]], pu[tri[:, 2]] - pu[tri[:, 0]])
        nv_ = np.zeros((m, 3))
        for k_ in range(3):
            np.add.at(nv_, tri[:, k_], N_)
        nv_ /= np.maximum(np.linalg.norm(nv_, axis=1, keepdims=True), 1e-12)
        at = wu[:, br].sum(1)
        x = np.abs(pu[:, 0] - mx_)
        lim *= 1.25
        zona = (pu[:, 2] > seg[tor[0]][0][2]) & ~Z["pelo"] & ((wu[:, ca] < 0.5) if ca is not None else True)
        enc = np.zeros(m, bool)
        fina = np.zeros(m, bool)
        for v_ in np.flatnonzero(zona):
            d_ = Vector(-nv_[v_])
            o_ = Vector(pu[v_]) + d_ * 0.0008 * H
            mio = vec.get(int(v_), {int(v_)})
            for _ in range(5):
                c_, n_, i_, _d = arbol.ray_cast(o_, d_, 0.2 * H)
                if c_ is None:
                    fina[v_] = True
                    break
                if not (set(int(y) for y in tri[i_]) & mio):
                    di = (c_ - Vector(pu[v_])).length
                    cara_ = float(np.dot(N_[i_], np.array(d_))) < 0
                    if cara_ and di < 0.05 * H:
                        enc[v_] = True
                        break
                    if not cara_ and di > 0.012 * H:
                        break  # un cuerpo macizo, no una tela
                o_ = c_ + d_ * 0.0004 * H

        def trozos(S_):
            vis = set()
            T_ = []
            for a_ in np.flatnonzero(S_):
                a_ = int(a_)
                if a_ in vis:
                    continue
                Q_ = [a_]
                vis.add(a_)
                C_ = []
                while Q_:
                    b_ = Q_.pop()
                    C_.append(b_)
                    for y in vec.get(b_, ()):
                        if S_[y] and y not in vis:
                            vis.add(y)
                            Q_.append(y)
                T_.append(C_)
            return T_

        for C_ in trozos(enc):
            x_ = pu[C_, 0] - mx_
            if len(C_) < 12 or x_.min() > -0.04 * H or x_.max() < 0.04 * H or at[C_].max() < 0.05 or np.abs(x_).max() > lim:
                continue
            S_ = np.zeros(m, bool)
            S_[C_] = True
            Q_ = list(C_)  # el borde y el reves, que no tienen nada debajo, van con el resto
            while Q_:
                for y in vec.get(Q_.pop(), ()):
                    if not S_[y] and (fina[y] or enc[y]) and zona[y] and x[y] < lim:
                        S_[y] = True
                        Q_.append(y)
            j = np.flatnonzero(S_)
            print("CUELLO encima de la camisa", len(j), "puntos", pu[j].min(0).round(3), pu[j].max(0).round(3))
            e_ = wu[np.ix_(j, br)].sum(1)
            wu[np.ix_(j, br)] = 0
            wu[j, tor[-1]] += e_
    if tor and ca is not None and "neck" in hu:  # el cuello de la ropa se queda con el torso: no se inclina con la cabeza
        cu_ = hu.index("neck")
        zc_, zn_ = seg[ca][0][2], seg[cu_][0][2]
        k_ = np.clip((zn_ - 0.005 * H - pu[:, 2]) / (0.03 * H), 0, 1)  # el pecho no gira con el cuello
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            if wu[j, ca].mean() < 0.5 and wu[np.ix_(j, tor)].sum(1).max() > 0.3:
                e_ = wu[j][:, [ca, cu_]] * k_[j][:, None]
                wu[np.ix_(j, [ca, cu_])] -= e_
                wu[j, tor[-1]] += e_.sum(1)
        GR_ = {}
        for t_, k_ in zip(tri, tmat):
            GR_.setdefault(k_, []).append(t_)
        for k_, F_ in GR_.items():
            pa = {}

            def raiz(i):
                pa.setdefault(i, i)
                while pa[i] != i:
                    pa[i] = pa[pa[i]]
                    i = pa[i]
                return i

            for t_ in F_:
                a_ = raiz(int(t_[0]))
                pa[raiz(int(t_[1]))] = a_
                pa[raiz(int(t_[2]))] = raiz(a_)
            C_ = {}
            for i in list(pa):
                C_.setdefault(raiz(i), []).append(i)
            for j in C_.values():
                j = np.array(j)
                z = pu[j, 2]
                e_ = wu[np.ix_(j, [ca, cu_])].sum(1)
                if (
                    e_.max() < 0.02
                    or Z["pelo"][j].mean() > 0.5
                    or z.max() > zc_ + 0.025 * H
                    or np.ptp(pu[j, 0]) < 0.05 * H
                    or wu[np.ix_(j, tor)].sum(1).max() < 0.3
                ):
                    continue
                q = pu[j[z > z.max() - 0.025 * H]]
                if z.max() > zn_ - 0.004 * H and np.ptp(q[:, 0]) < 0.1 * H:
                    continue  # eso si es piel del cuello (o un cuello de camisa pegado a el)
                print("ROPA sin cabeza", k_, len(j), "ancho %.3f" % np.ptp(q[:, 0]))
                wu[np.ix_(j, [ca, cu_])] = 0
                wu[j, tor[-1]] += e_
    pr = [i for i, x in enumerate(hu) if x in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
    if (
        "hips" in hu and "UpperLeg" in hu and "LowerLeg" in hu
    ):  # camisas y chaquetas que acaban en la cadera no se suben con el muslo
        zm, zr = seg[hu.index("UpperLeg")][0][2], seg[hu.index("LowerLeg")][0][2]
        ic = hu.index("hips")
        jun_ = {}
        for i, k in enumerate(np.rint(pu / (0.0006 * H)).astype(int).tolist()):
            jun_.setdefault(tuple(k), []).append(i)
        jun_ = {k: np.array(v) for k, v in jun_.items() if len(v) > 1}
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            for l, fue in (("left", pu[j, 0].min() > mx_ - 0.01 * H), ("right", pu[j, 0].max() < mx_ + 0.01 * H)):
                if fue and len(j) > 7:  # correas de un muslo: la otra pierna no las toca
                    for i in [i for i in pr if pelar(B[i].name)[0] not in ("", l)]:
                        k = next((k for k in pr if hu[k] == hu[i] and pelar(B[k].name)[0] == l), None)
                        if k is not None:
                            wu[j, k] += wu[j, i]
                            wu[j, i] = 0
            if pu[j, 2].min() > zm - 0.01 * H and wu[np.ix_(j, pr)].max() > 0:  # bolsos y cinturones: todo por encima del muslo
                wu[j, ic] += wu[np.ix_(j, pr)].sum(1)
                wu[np.ix_(j, pr)] = 0
                if (
                    np.ptp(pu[j, 2]) < 0.09 * H
                    and pu[j, 0].min() < mx_ - 0.05 * H
                    and pu[j, 0].max() > mx_ + 0.05 * H
                    and np.ptp(pu[j, 1]) > 0.08 * H
                ):
                    wu[j] = wu[j].mean(0)
            if pu[j, 2].min() > zr + 0.55 * (zm - zr) and pu[j, 0].min() < mx_ - 0.03 * H and pu[j, 0].max() > mx_ + 0.03 * H:
                # si por abajo esta cosida a las piernas es la piel de la cadera, no una camisa
                q = np.concatenate([k_ for k_ in jun_.values() if c in Z["isla"][k_] and len(set(Z["isla"][k_])) > 1] or [[]])
                q = [
                    x
                    for x in q.astype(int)
                    if Z["isla"][x] != c
                    and wu[x, pr].sum() > 0.6
                    and pu[Z["isla"] == Z["isla"][x], 2].min() < zr + 0.3 * (zm - zr)
                ]
                if len(q) >= 6:
                    print("CADERA cosida a las piernas", c, len(q))
                    continue
                wu[j, ic] += wu[np.ix_(j, pr)].sum(1)
                wu[np.ix_(j, pr)] = 0
    if ca is not None and "chest" in hu:  # cabezas con puas o melena por detras: toda la pieza va con la cabeza
        cy, cz = seg[ca][0][1], seg[ca][0][2]
        for c in np.unique(Z["isla"]):
            j = np.flatnonzero(Z["isla"] == c)
            q = pu[j]
            if (
                wu[j, ca].mean() > 0.4
                and q[:, 2].max() > cz + 0.1 * H
                and ((q[:, 2] < cz - 0.03 * H) & (q[:, 1] < cy - 0.01 * H)).mean() < 0.03
            ):
                wu[j] = 0
                wu[j, ca] = 1
    if ca is not None:
        q = Z["pelo"]
        wu[q] = 0
        wu[q, ca] = 1  # el pelo va con la cabeza
    if len(ojo) == 2:
        Z["zcab"] = seg[hu.index("head")][0][2] if "head" in hu else Z["z0"] + 0.5 * H
        for l, j in buscar_ojos(Z).items():
            b = next(i for i in ojo if pelar(B[i].name)[0] == l)
            z = pu[j]
            an_ = np.ptp(z, axis=0)
            wu[j] = 0
            js = set(int(k) for k in j)
            so_ = 0
            for v_ in j:  # ojos dibujados sobre la piel (calcomanias): si giran se hunden en la cara
                o_ = Vector(pu[v_]) - Vector((0, 0.0005 * H, 0))
                for _ in range(6):
                    c_, n_, i_, _d = arbol.ray_cast(o_, Vector((0, 1, 0)), 0.03 * H)
                    if c_ is None:
                        break
                    if not (set(int(y) for y in tri[i_]) & js):
                        so_ += float(np.cross(pu[tri[i_][1]] - pu[tri[i_][0]], pu[tri[i_][2]] - pu[tri[i_][0]])[1]) < 0
                        break
                    o_ = c_ + Vector((0, 0.0003 * H, 0))
            if ca is not None and so_ <= 0.6 * len(j) and not ojo_gira(L, u, pu, j, seg[b][0], an_, H):
                print("OJO", l, "el iris se dobla al mirar: lo dejo fijo")
                avisar(traduce("Los ojos no están hechos para girar: los dejo fijos"))
                so_ = len(j)
            print("OJO", l, "sobre la piel %.2f" % (so_ / max(len(j), 1)))
            if ca is not None and so_ > 0.6 * len(j):
                wu[j, ca] = 1
                continue
            if ca is not None and an_[1] < 0.6 * max(
                an_[0], an_[2]
            ):  # ojo plano: el borde se queda en la cara y solo se mueve el iris, asi no deja huecos
                ce = (z.min(0) + z.max(0)) / 2
                ra = np.sqrt(((z[:, 0] - ce[0]) / (an_[0] / 2)) ** 2 + ((z[:, 2] - ce[2]) / (an_[2] / 2)) ** 2)
                k_ = np.clip((0.92 - ra) / 0.4, 0, 1)
                k_ = k_ * k_ * (3 - 2 * k_)
                wu[j, b] = k_
                wu[j, ca] = 1 - k_
            else:
                wu[j, b] = 1
    wu = np.hstack([wu, np.zeros((m, len(nf)))])
    nom = [b.name for b in B] + [b.name for b in nf]
    if "hips" in hu:  # coletas, corbatas y faldas: a sus propias cadenas
        cad = {}
        for b in nf:
            q = re.match(r"(.+)_(\d+)$", b.name)
            cad.setdefault(q.group(1) if q else b.name, []).append((int(q.group(2)) if q else 0, b))
        cad = {k: [b for _, b in sorted(v, key=lambda x: x[0])] for k, v in cad.items()}
        ip = lambda b: nom.index(b.name)
        for t in sorted(colg, key=lambda t: t["tipo"] == "Pegada"):
            j = t["idx"]
            z = pu[j]
            if t["tipo"] == "Pegada":  # se mueve igual que la tela que tiene debajo
                c_ = np.flatnonzero(
                    (Z["isla"] != Z["isla"][j[0]])
                    & ~Z["pelo"]
                    & (wu[:, [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand", "head")]].sum(1) < 0.3)
                )
                q = np.linalg.norm(z[:, None] - pu[c_][None], axis=2)
                o = np.argsort(q, 1)[:, :8]
                g = 1 / (np.take_along_axis(q, o, 1) + 0.01 * H) ** 2
                g /= g.sum(1, keepdims=True)
                x = (wu[c_[o]] * g[:, :, None]).sum(1)
                zz = np.argsort(z[:, 2])
                y = z[zz, 2]
                x = np.array(
                    [(x * (e := np.exp(-(((z[:, 2] - h_) / (0.03 * H)) ** 2)))[:, None]).sum(0) / e.sum() for h_ in z[:, 2]]
                )
                wu[j] = x / x.sum(1, keepdims=True)
                continue
            if t["tipo"] == "Cola":
                F = [k for k in cad if k.startswith("Cola") and np.linalg.norm(sg(cad[k][0])[0] - t["linea"][0]) < 0.03 * H]
                if not F:
                    continue
                Z["tapado"][j] = False
                b = cad[F[0]]
                n = len(b)
                y = t["t"] * n / (len(t["linea"]) - 1)
                k0 = np.clip((0.5 - y) / 0.5, 0, 1)
                pi_ = [i for i, x in enumerate(hu) if x in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
                if t["cosida"]:  # el arranque de la cola es de la cadera: no lo estiran las piernas
                    me_ = set(j.tolist())
                    bo_ = [v for v in j.tolist() if any(k not in me_ for k in vec.get(v, ()))]
                    cerca = recorrer(pu, {v: vec.get(v, ()) for v in np.flatnonzero(pu[:, 1] > t["atras"]).tolist()}, bo_)
                    for v, d_ in cerca.items():
                        g_ = 1.0 if v in me_ else min(1.0, max(0.0, 1.5 - d_ / (0.1 * H)))
                        e_ = wu[v, pi_] * g_
                        wu[v, pi_] -= e_
                        wu[v, hu.index("hips")] += e_.sum()
                an_ = wu[j].copy()
                if not t["cosida"]:
                    an_[:] = 0
                    an_[:, hu.index("hips")] = 1
                wu[j] = an_ * k0[:, None]
                x = np.clip(y - 0.5, 0, n - 1 - 1e-6)
                i0 = np.floor(x).astype(int)
                f = x - i0
                f = f * f * (3 - 2 * f)
                for c in range(n):
                    q = i0 == c
                    wu[j[q], ip(b[c])] += ((1 - k0) * (1 - f))[q]
                    if c + 1 < n:
                        wu[j[q], ip(b[c + 1])] += ((1 - k0) * f)[q]
                continue
            if t["tipo"] == "Capa":
                F = sorted((k for k in cad if k.startswith("Capa")), key=lambda k: int(re.sub(r"\D", "", k) or 0))
                if len(F) < 2:
                    continue
                Z["tapado"][j] = False
                LI = t["lineas"]
                n = len(cad[F[0]])
                nC = len(F)
                wx = np.interp(z[:, 2], t["zz"], t["an"])
                cx = np.interp(z[:, 2], t["zz"], t["cx"])
                c_ = np.clip(((z[:, 0] - cx) / wx * 0.5 + 0.5) * nC - 0.5, 0, nC - 1 - 1e-6)
                i0 = np.floor(c_).astype(int)
                f = c_ - i0
                f = f * f * (3 - 2 * f)
                zt, zb = LI[0][0][2], LI[0][-1][2]
                y = np.clip((zt - z[:, 2]) / (zt - zb) * n, 0, n)
                k0 = np.clip((0.6 - y) / 0.6, 0, 1)
                k0 = np.where(z[:, 1] < t["ym"], 1, k0)
                x = np.clip(y - 0.5, 0, n - 1 - 1e-6)
                r0 = np.floor(x).astype(int)
                g = x - r0
                wu[j] = 0
                wu[j, tor[-1]] = k0
                for ii, h_ in ((i0, 1 - f), (i0 + 1, f)):
                    for c in range(nC):
                        for q_ in range(n):
                            for rr_, g_ in ((r0, 1 - g), (r0 + 1, g)):
                                q = (ii == c) & (rr_ == q_)
                                wu[j[q], ip(cad[F[c]][q_])] += ((1 - k0) * h_ * g_)[q]
                continue
            if t["tipo"] == "Falda":
                F = sorted((k for k in cad if k.startswith("Falda")), key=lambda k: int(re.sub(r"\D", "", k) or 0))
                if len(F) < 3:
                    continue
                Z["tapado"][j] = False  # los dobleces de los pliegues no son piel escondida
                an = (np.arctan2(z[:, 1] - t["ce"][1], z[:, 0] - t["ce"][0]) % (2 * math.pi)) / (2 * math.pi) * len(F)
                i0 = np.floor(an).astype(int) % len(F)
                f = an - np.floor(an)
                y = np.clip((t["z"][0] - z[:, 2]) / (t["z"][0] - t["z"][1]), 0, 1)
                k0 = np.clip((0.4 - y) / 0.3, 0, 1)
                wu[j] = 0
                wu[j, hu.index("hips")] = k0
                for ii, g in ((i0, 1 - f), ((i0 + 1) % len(F), f)):
                    for c in range(len(F)):
                        q = ii == c
                        b = cad[F[c]]
                        s2 = np.clip((y - 0.5) / 0.3, 0, 1) if len(b) > 1 else 0 * y
                        wu[j[q], ip(b[0])] += ((1 - k0) * g * (1 - s2))[q]
                        if len(b) > 1:
                            wu[j[q], ip(b[1])] += ((1 - k0) * g * s2)[q]
                for c in np.unique(Z["isla"]):  # la pretina va con la falda
                    x = np.flatnonzero(Z["isla"] == c)
                    if (
                        c == Z["isla"][j[0]]
                        or np.ptp(pu[x, 2]) > 0.07 * H
                        or pu[x, 2].min() < z[:, 2].max() - 0.03 * H
                        or Z["pelo"][x].any()
                    ):
                        continue
                    if (np.linalg.norm(pu[x][:, None] - z[None], axis=2).min(1) < 0.001 * H).sum() >= 4:
                        wu[x] = 0
                        wu[x, hu.index("hips")] = 1
                        Z["tapado"][x] = False
            else:
                C = [
                    (np.linalg.norm(sg(v[0])[0] - t["linea"][0]), k)
                    for k, v in cad.items()
                    if not k.startswith(("Falda", "Capa", "Cola")) and (t["tipo"] != "Pelo" or k.startswith("Pelo"))
                ]
                if not C or min(C)[0] > 0.08 * H:
                    continue
                b = cad[min(C)[1]]
                n = len(b)
                y = np.clip((z[:, 2].max() - z[:, 2]) / np.ptp(z[:, 2]) * n, 0, n)
                pa = b[0].parent.name
                wu[j] = 0
                k0 = np.clip((0.35 - y) / 0.35, 0, 1)
                wu[j, nom.index(pa)] = k0
                x = np.clip(y - 0.5, 0, n - 1 - 1e-6)
                i0 = np.floor(x).astype(int)
                f = x - i0
                for c in range(n):
                    q = i0 == c
                    wu[j[q], ip(b[c])] += ((1 - k0) * (1 - f))[q]
                    if c + 1 < n:
                        wu[j[q], ip(b[c + 1])] += ((1 - k0) * f)[q]
    if tor:
        vestir(Z, wu, tri, arbol, vec, suel, hu, tor)
    junto = {}  # bordes de piezas distintas que se tocan: mismos pesos, quedan cosidos
    for i, k in enumerate(np.c_[np.rint(pu / (0.0004 * H)), Z["lado"]].astype(int).tolist()):
        junto.setdefault(tuple(k), []).append(i)
    for k in junto.values():
        if len(k) > 1 and not any(wu[k][:, i].max() > 0 for i in ojo):
            wu[k] = wu[k].mean(0)
    ex_ = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]
    zp_ = [seg[i][0][2] for i, x in enumerate(hu) if x == "UpperLeg"]
    brz = wu[:, [i for i in ex_ if hu[i] in ("UpperArm", "LowerArm", "Hand")]].sum(1) > 0.5
    Z["tapado"] &= (
        ~Z["pelo"] & (wu[:, ex_].sum(1) > 0.5) & (brz | (pu[:, 2] < (min(zp_) if zp_ else 9e9) - 0.03 * H))
    )  # solo se esconde piel de brazos y piernas, nunca pelo ni ropa que cuelga
    toca = {}
    for t, x in enumerate(tri.tolist()):
        for k in x:
            if Z["tapado"][k]:
                toca.setdefault(k, []).append(t)
    for c in np.unique(Z["isla"][Z["tapado"]]):  # punos, correas y hebillas no son piel: no se esconden
        j = np.flatnonzero(Z["isla"] == c)
        if np.linalg.norm(np.ptp(pu[j], axis=0)) < 0.13 * H:
            Z["tapado"][j] = False
            continue
        x = j[Z["tapado"][j]]
        x = x[:: max(1, len(x) // 80)]
        deb = 0
        for v in x.tolist():  # si debajo hay otra cosa que mira hacia afuera, esto es tela y se queda entera
            n_ = sum(
                (np.cross(pu[tri[t][1]] - pu[tri[t][0]], pu[tri[t][2]] - pu[tri[t][0]]) for t in toca.get(v, ())), np.zeros(3)
            )
            d_ = Vector(-n_).normalized()
            o_ = Vector(pu[v]) + d_ * 0.0003 * H
            for _ in range(4):
                c_, _n, i_, _d = arbol.ray_cast(o_, d_, 0.03 * H)
                if c_ is None:
                    break
                if Z["isla"][tri[i_][0]] != c:
                    f_ = np.cross(pu[tri[i_][1]] - pu[tri[i_][0]], pu[tri[i_][2]] - pu[tri[i_][0]])
                    deb += float(f_ @ n_) > 0
                    break
                o_ = c_ + d_ * 0.0004 * H
        if deb > 0.35 * len(x):
            print("TELA no se esconde", int(c), len(j), "%.2f" % (deb / len(x)))
            Z["tapado"][j] = False
    w = wu[u]
    for (i0, i1), o in zip(D, L):
        x = w[i0:i1].copy()
        c = np.sort(x, 1)[:, -4][:, None] if x.shape[1] >= 4 else 0
        x[x < np.maximum(c, 0.02)] = 0
        x /= np.maximum(x.sum(1, keepdims=True), 1e-9)
        for n in nom:
            if n in o.vertex_groups:
                o.vertex_groups.remove(o.vertex_groups[n])
        for b in np.flatnonzero(x.max(0) > 0):
            g = o.vertex_groups.new(name=nom[b])
            X = np.round(x[:, b], 3)
            for val in np.unique(X[X > 0]):
                g.add(np.flatnonzero(X == val).tolist(), float(val), "REPLACE")
        if "Tapado por ropa" in o.vertex_groups:
            o.vertex_groups.remove(o.vertex_groups["Tapado por ropa"])
        q = np.flatnonzero(Z["tapado"][u[i0:i1]])
        if len(q):
            o.vertex_groups.new(name="Tapado por ropa").add(q.tolist(), 1.0, "REPLACE")
        if not any(z.type == "ARMATURE" for z in o.modifiers):
            o.modifiers.new("Armature", "ARMATURE")
        next(z for z in o.modifiers if z.type == "ARMATURE").object = a
        if o.parent != a:
            mw = o.matrix_world.copy()
            o.parent = a
            o.matrix_parent_inverse = a.matrix_world.inverted()
            o.matrix_world = mw


def vestir(Z, wu, tri, arbol, vec, suel, hu, tor):
    """lo que va junto se mueve junto: la piel del torso con la ropa que la tapa, y los adornos con la capa que los lleva"""
    from mathutils import Vector
    from mathutils.kdtree import KDTree

    pu, H, m, isla = Z["pu"], Z["H"], Z["m"], Z["isla"]
    IS = [np.flatnonzero(isla == c) for c in np.unique(isla)]
    N_ = np.cross(pu[tri[:, 1]] - pu[tri[:, 0]], pu[tri[:, 2]] - pu[tri[:, 0]])
    N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-12)
    nv = np.zeros((m, 3))
    for k in range(3):
        np.add.at(nv, tri[:, k], N_)
    nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-12)
    chica = np.zeros(m, bool)
    for j in IS:
        chica[j] = np.linalg.norm(np.ptp(pu[j], axis=0)) < 0.11 * H
    ua = [i for i, x in enumerate(hu) if x == "UpperArm"]
    cab = [i for i, x in enumerate(hu) if x in ("neck", "head")]
    no = Z["pelo"] | suel | chica
    q = np.flatnonzero(~no & (wu[:, tor + ua].sum(1) > 0.4) & (wu[:, cab].sum(1) < 0.6))
    enc = {}
    doble = {}
    for v in q.tolist():
        d = Vector(-nv[v])  # tela con forro: las dos caras van iguales, aunque entre medio se cuele la camisa
        o = Vector(pu[v]) + d * 0.0003 * H
        for _ in range(4):
            c, _n, i, _d = arbol.ray_cast(o, d, 0.01 * H)
            if c is None or (c - Vector(pu[v])).length > 0.01 * H or set(tri[i].tolist()) & vec.get(v, {v}):
                break
            if not no[tri[i]].any() and N_[i] @ nv[v] < -0.15 and isla[tri[i][0]] == isla[v]:
                g = 1 / (np.linalg.norm(pu[tri[i]] - np.array(c), axis=1) + 1e-4 * H)
                doble[v] = (tri[i], g / g.sum())
                break
            o = c + d * 0.0004 * H
        d = Vector(nv[v])
        o = Vector(pu[v]) + d * 0.0003 * H
        mio = vec.get(v, {v})
        for _ in range(4):
            c, _n, i, _d = arbol.ray_cast(o, d, 0.022 * H)
            if c is None or (c - Vector(pu[v])).length > 0.022 * H:
                break
            t = tri[i]
            if not (set(t.tolist()) & mio) and not no[t].any() and float(N_[i] @ nv[v]) > 0.3:
                g = 1 / (np.linalg.norm(pu[t] - np.array(c), axis=1) + 1e-4 * H)
                enc[v] = (t, g / g.sum())
                break
            o = c + d * 0.0004 * H
    kd = KDTree(max(len(q), 1))  # forro calcado de la tela: punto con punto, sin mezclar lo de los lados
    for v in q.tolist():
        kd.insert(pu[v], v)
    kd.balance()
    par = {}
    for v in q.tolist():
        for co, k, _d in kd.find_range(pu[v], 0.009 * H):  # del mas cercano al mas lejano
            if k in vec.get(v, {v}) or k == v or isla[k] != isla[v] or nv[k] @ nv[v] > -0.3:
                continue
            r = pu[k] - pu[v]
            if r @ nv[v] < 0 and r @ nv[k] > 0:  # cada una a la espalda de la otra: es grosor, no dos cosas enfrentadas
                par[v] = k
                break
    for v, k in par.items():
        if par.get(k) == v:
            doble[v] = (np.array([k]), np.ones(1))
    for _ in range(6 if doble else 0):
        x = {v: 0.5 * wu[v] + 0.5 * (wu[t] * g[:, None]).sum(0) for v, (t, g) in doble.items()}
        for v, y in x.items():
            wu[v] = y
    if enc:
        for _ in range(4):  # varias capas: el movimiento baja de la de afuera a la de adentro
            x = {v: (wu[t] * g[:, None]).sum(0) for v, (t, g) in enc.items()}
            for v, y in x.items():
                wu[v] = y
        den = np.zeros(m, bool)
        den[list(enc)] = True
        ani = den.copy()
        for _ in range(3):
            for v in np.flatnonzero(ani).tolist():
                ani[list(vec.get(v, ()))] = True
        bor = [v for v in np.flatnonzero(ani & ~den & ~no).tolist() if vec.get(v)]
        for _ in range(3):  # donde acaba la ropa el cambio es gradual
            x = [0.5 * wu[v] + 0.5 * wu[list(vec[v])].mean(0) for v in bor]
            for v, y in zip(bor, x):
                wu[v] = y
        print("VESTIR piel con su ropa", len(enc))
        for v, k in par.items():  # el cambio gradual pudo separar otra vez la tela de su forro
            if v < k and par.get(k) == v:
                wu[v] = wu[k] = (wu[v] + wu[k]) / 2
    from mathutils.bvhtree import BVHTree

    gr = tri[~no[tri].any(1)]  # botones, hebillas y medallas: rigidos, pero con el mismo movimiento que la tela de abajo
    if len(gr):
        ab = BVHTree.FromPolygons([tuple(x) for x in pu], [tuple(int(k) for k in x) for x in gr], all_triangles=True)
        bra = [i for i, x in enumerate(hu) if x in ("UpperArm", "LowerArm", "Hand")]
        cen = tor + ua + [i for i, x in enumerate(hu) if x == "Shoulder"]
        n = 0
        for j in IS:
            if not chica[j[0]] or Z["pelo"][j].any() or suel[j].any() or wu[np.ix_(j, cab)].sum(1).mean() > 0.5:
                continue
            y = []
            di = []
            for v in j[:: max(1, len(j) // 24)].tolist():
                c, _n, i, d = ab.find_nearest(Vector(pu[v]), 0.03 * H)
                if c is None:
                    di.append(1)
                    continue
                g = 1 / (np.linalg.norm(pu[gr[i]] - np.array(c), axis=1) + 1e-4 * H)
                y.append((wu[gr[i]] * (g / g.sum())[:, None]).sum(0))
                di.append(d)
            if np.median(di) < 0.012 * H and (y := np.mean(y, axis=0))[cen].sum() > 0.6:
                if abs(y[bra].sum() - wu[np.ix_(j, bra)].sum(1).mean()) > 0.2:
                    continue  # una pulsera es del brazo aunque el chaleco le quede mas cerca
                wu[j] = y / y.sum()
                n += 1
        # cadenas: eslabones iguales que se tocan. Si cada uno sigue a su pedazo de tela, se sueltan
        es = [j for j in IS if chica[j[0]] and 6 <= len(j) and not Z["pelo"][j].any() and not suel[j].any()]
        es = [j for j in es if wu[np.ix_(j, cab)].sum(1).mean() < 0.5 and wu[np.ix_(j, cen)].sum(1).mean() > 0.6]
        ta = [np.linalg.norm(np.ptp(pu[j], axis=0)) for j in es]
        ce = np.array([pu[j].mean(0) for j in es]).reshape(-1, 3)
        ve = [[] for _ in es]
        for x in range(len(es)):
            for y in np.flatnonzero(np.linalg.norm(ce - ce[x], axis=1) < 1.1 * ta[x]).tolist():
                if y > x and len(es[x]) == len(es[y]) and max(ta[x], ta[y]) < 1.4 * min(ta[x], ta[y]):
                    if np.linalg.norm(pu[es[x]][:, None] - pu[es[y]][None], axis=2).min() < 0.3 * ta[x]:
                        ve[x].append(y)
                        ve[y].append(x)
        ya = set()
        for x in range(len(es)):
            gr_ = [x]
            for y in gr_:
                gr_ += [k for k in ve[y] if k not in gr_]
            if x in ya or len(gr_) < 4:
                continue
            ya |= set(gr_)
            w_ = {k: wu[es[k]].mean(0) for k in gr_}
            for _ in range(4 * len(gr_)):
                w_ = {k: 0.5 * w_[k] + 0.5 * np.mean([w_[y] for y in ve[k]], axis=0) for k in gr_}
            for k in gr_:
                wu[es[k]] = w_[k] / max(w_[k].sum(), 1e-9)
            print("VESTIR cadena de", len(gr_), "eslabones")
        print("VESTIR adornos con su tela", n)
    if Z["capa"].any():

        def arbol_de(j):
            k = KDTree(len(j))
            for i in j.tolist():
                k.insert(pu[i], i)
            k.balance()
            return k

        cu = [j for j in IS if not Z["capa"][j].any() and np.linalg.norm(np.ptp(pu[j], axis=0)) > 0.5 * H]
        kc = arbol_de(np.flatnonzero(Z["capa"]))
        kb = arbol_de(np.concatenate(cu)) if cu else None
        n = 0
        for j in IS:
            if Z["capa"][j].any() or Z["pelo"][j].any() or np.linalg.norm(np.ptp(pu[j], axis=0)) > 0.5 * H:
                continue
            x = j[:: max(1, len(j) // 60)]
            dc = np.median([kc.find(pu[i])[2] for i in x])
            if dc > 0.014 * H or (kb and np.median([kb.find(pu[i])[2] for i in x]) < 1.5 * dc):
                continue
            for i in j.tolist():
                e = kc.find_n(pu[i], 4)
                g = np.array([1 / (d + 0.002 * H) for _c, _i, d in e])
                wu[i] = (wu[[k for _c, k, _d in e]] * (g / g.sum())[:, None]).sum(0)
            n += 1
        print("VESTIR adornos con la capa", n)


def poner_colgantes(L, a):
    """crea las cadenas de huesos con fisica"""
    from mathutils import Vector

    Z = piezas(L)
    H = Z["H"]
    hu = {AL.get(pelar(b.name)[1]): b for b in a.data.bones if not pelar(b.name)[0]}
    seg = [(np.array(b.head_local), np.array(b.tail_local)) for b in a.data.bones if AL.get(pelar(b.name)[1]) != "Eye"]
    homb = [b.head_local.z for b in a.data.bones if AL.get(pelar(b.name)[1]) == "UpperArm"]
    T = buscar_colgantes(Z, seg, hu["hips"].head_local.z, max(homb, default=1e9))
    C = []
    n = 0
    if sum(t["tipo"] == "Pelo" for t in T) > 4:  # melena de muchos mechones: comparten cadenas, asi no se separan
        T = [t for t in T if t["tipo"] != "Pelo"]
        a["vrm_melena"] = True
    for t in T:
        if t["tipo"] == "Pegada":
            continue
        if t["tipo"] == "Capa":
            C += (
                [("Capa%d" % (i + 1), l, "UpperChest", "CAPA") for i, l in enumerate(t["lineas"])]
                if not any(c[0] == "Capa1" for c in C)
                else []
            )
            continue
        if t["tipo"] == "Falda":
            C += (
                [("Falda%d" % (i + 1), l, "Hips", "FALDA") for i, l in enumerate(t["lineas"])]
                if not any(c[0] == "Falda1" for c in C)
                else []
            )
        else:
            n += 1
            if t["tipo"] == "Cola":
                C.append(("Cola%d" % n, t["linea"], "Hips", "COLA"))
                continue
            p = t["linea"][0]
            pa = (
                "Head"
                if t["tipo"] == "Pelo" or p[2] > hu["head"].head_local.z
                else min(
                    ("Neck", "UpperChest", "Chest", "Spine", "Hips"),
                    key=lambda k: (k == "Neck") * 9
                    + np.linalg.norm(
                        np.array(a.data.bones[k].head_local + a.data.bones[k].tail_local) / 2 * [0, 0, 1] - p * [0, 0, 1]
                    ),
                )
            )
            C.append(("%s%d" % (t["tipo"], n), t["linea"], pa, "PELO" if t["tipo"] == "Pelo" else "FIRME"))
    if not C:
        return []
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    E = a.data.edit_bones
    for nm, l, pa, _ in C:
        p = E[pa]
        for i in range(len(l) - 1):
            b = E.new("%s_%d" % (nm, i + 1))
            b.head = Vector(l[i])
            b.tail = Vector(l[i + 1])
            b.parent = p
            p = b
    bpy.ops.object.mode_set(mode="OBJECT")
    for nm, l, _, k in C:
        for i in range(len(l) - 1):
            a.data.bones["%s_%d" % (nm, i + 1)]["vrm_fisica"] = k
    return [c[0] for c in C]


sin_tilde = lambda t: "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def es_ojo(o):
    return bool(
        re.search(
            r"(^|[^a-z])(r|l|left|right)?_?(eye|ojo|iris|pupil)s?(?!.?(brow|lash|lid|expres))",
            re.sub(r"(?<=[a-z])(?=[A-Z])", "_", sin_tilde(o.name)).lower(),
        )
    )


def sueltas(c):
    return [
        o
        for o in c.scene.objects
        if o.type == "MESH"
        and not o.hide_render
        and not o.name.startswith("WGT-")
        and o.visible_get()
        and not o.find_armature()
        and len(o.data.polygons)
    ]


def mechones(L, a, H):
    """pelo que cuelga de un modelo que ya trae huesos -> lista de cadenas.   No toca nada, solo mide"""
    Z = piezas(L)
    al, pu, u, m = Z["H"], Z["pu"], Z["u"], Z["m"]
    M = np.array(a.matrix_world)
    cab = (M @ [*a.data.bones[H["head"]].head_local, 1])[:3]
    nom = {}  # que dice el nombre de la malla de cada punto
    we = np.zeros(m)  # cuanto sigue cada punto a la cabeza, y si ya lo mueve otro hueso suelto
    otro = np.zeros(m)
    hum = set(H.values())
    k = 0
    for o in L:
        ng = {g.index: g.name for g in o.vertex_groups}
        t = {"cara"} if es_cara(o) else set()
        for i in range(k, k + len(o.data.vertices)):
            nom.setdefault(u[i], set()).update(t)
        for v in o.data.vertices:
            t = {ng[g.group]: g.weight for g in v.groups if ng.get(g.group) in a.data.bones and g.weight > 0}
            s_ = sum(t.values())
            if s_:
                we[u[k + v.index]] = t.get(H["head"], 0) / s_
                otro[u[k + v.index]] = sum(x for n, x in t.items() if n not in hum) / s_
        k += len(o.data.vertices)
    IS = {c: np.flatnonzero(Z["isla"] == c) for c in np.unique(Z["isla"])}
    pel = [j for j in IS.values() if Z["pelo"][j].mean() > 0.5 and we[j].mean() + otro[j].mean() > 0.6]
    pel = [j[Z["pelo"][j]] for j in pel]  # si la cara esta pegada al pelo en algun punto, solo cuenta el pelo
    if not pel:  # sin nombres que ayuden: piezas de la cabeza que nacen arriba y bajan del cuello
        pel = [
            j
            for j in IS.values()
            if we[j].mean() > 0.9 and pu[j, 2].max() > cab[2] + 0.05 * al and pu[j, 2].min() < cab[2] - 0.08 * al and len(j) > 7
        ]
    if not pel:
        return [], False
    todo = np.concatenate(pel)
    if otro[todo].mean() > 0.3:
        return [], True  # ya trae sus propios huesos
    top = pu[todo, 2].max()
    za = cab[2] + 0.42 * (top - cab[2])  # a la altura de las orejas: de ahi para arriba el pelo va pegado a la cabeza
    cen = np.array([cab[0], np.median(pu[todo][pu[todo, 2] > za][:, 1]), 0]) if (pu[todo, 2] > za).any() else cab
    G = []
    for j in sorted(pel, key=lambda j: pu[j, 2].min() - 1e-4 * len(j)):
        q = pu[j]
        b = q[q[:, 2] < za]
        lar = za - q[:, 2].min()
        if len(b) < 4 or lar < 0.06 * al:
            continue
        if b[:, 1].max() < cen[1] and np.abs(b[:, 0] - cab[0]).min() < 0.035 * al and q[:, 2].min() > cab[2] - 0.01 * al:
            continue  # flequillo: corto y delante de la cara, mejor quieto
        for g in G:  # mechones encimados comparten cadena, asi no se atraviesan
            d = np.array([np.linalg.norm(g["q"] - x, axis=1).min() for x in b[:: max(1, len(b) // 60)]])
            if np.median(d) < 0.022 * al and abs(np.median(b[:, 0]) - np.median(g["q"][:, 0])) < 0.05 * al:
                g["idx"] = np.r_[g["idx"], j]
                break
        else:
            G.append(dict(idx=j, q=b))
    usa = np.zeros(m, bool)
    for g in G:
        usa[g["idx"]] = True
    for _ in range(2):  # la segunda vuelta es para lo que cuelga de un adorno
        for j in sorted(IS.values(), key=len, reverse=True):  # adornos que cuelgan con el pelo (lazos, trenzas de cuerda)
            if usa[j].any() or we[j].mean() < 0.9 or Z["pelo"][j].mean() > 0.5 or not G or pu[j, 2].min() > za:
                continue
            if sum(bool(nom.get(i)) for i in j.tolist()) > 0.5 * len(j) or (
                pu[j, 0].min() < cab[0] - 0.02 * al < cab[0] + 0.02 * al < pu[j, 0].max() and pu[j, 1].min() < cen[1]
            ):
                continue  # la boca, los ojos o media cara: cruzan el centro por delante
            x = pu[j][:: max(1, len(j) // 40)]
            if pu[j, 2].max() > za + 0.1 * al or (pu[j, 1].mean() < cen[1] and abs(pu[j, 0].mean() - cab[0]) < 0.06 * al):
                continue  # la cara, el casco o los lentes no son pelo
            d = [np.median([np.linalg.norm(g["q"] - y, axis=1).min() for y in x]) for g in G]
            if min(d) < 0.015 * al:
                g = G[int(np.argmin(d))]
                g["idx"] = np.r_[g["idx"], j]
                g["q"] = np.r_[g["q"], pu[j]]
                usa[j] = True
    R = []
    for g in G:
        q = pu[g["idx"]]
        b = q[q[:, 2] < za]
        lo = b[:, 2].min()
        v = b[:, :2] - cen[:2]
        an = np.unwrap(np.r_[np.arctan2(*(b[:, :2].mean(0) - cen[:2])[::-1]), np.arctan2(v[:, 1], v[:, 0])])[1:]
        me = math.atan2(*(b[:, :2].mean(0) - cen[:2])[::-1])
        an = (np.arctan2(v[:, 1], v[:, 0]) - me + math.pi) % (2 * math.pi) - math.pi
        ancho = float(np.percentile(an, 95) - np.percentile(an, 5)) * float(np.median(np.linalg.norm(v, axis=1)))
        nC = int(np.clip(round(ancho / (0.07 * al)), 1, 5))
        nS = int(np.clip(round((za - lo) / (0.05 * al)), 2, 6))
        ce = np.percentile(an, 5) + (np.arange(nC) + 0.5) / nC * np.ptp(np.percentile(an, [5, 95]))
        zz = np.linspace(za, lo, nS + 1)
        LI = []
        for x in ce:
            l_ = []
            for z in zz:
                d = np.abs(b[:, 2] - z) / (0.03 * al) + (np.abs(an - x) / max(np.ptp(ce) / max(nC - 1, 1), 0.2) if nC > 1 else 0)
                e = np.argsort(d)[: max(4, len(b) // (4 * nC * nS))]
                l_.append(np.r_[b[e, :2].mean(0), z])
            l_ = np.array(l_)
            l_[1:-1, :2] = (l_[:-2, :2] + 2 * l_[1:-1, :2] + l_[2:, :2]) / 4
            LI.append(l_)
        R.append(dict(idx=g["idx"], lineas=LI, ce=ce, me=me, cen=cen, zz=zz))
    return [R, Z], False


def poner_pelo(c, a, L, H):
    """crea las cadenas del pelo y reparte sus pesos.   Solo cambia los puntos del pelo"""
    from mathutils import Vector

    r, ya = mechones(L, a, H)
    if not r:
        return 0, ya
    R, Z = r
    pu, u, m = Z["pu"], Z["u"], Z["m"]
    n0 = 1
    while "Pelo%d_1" % n0 in a.data.bones:
        n0 += 1
    c.view_layer.objects.active = a
    vis = a.hide_get()
    a.hide_set(False)
    bpy.ops.object.mode_set(mode="EDIT")
    I = a.matrix_world.inverted()
    NOM = []
    for t in R:
        t["nom"] = []
        for l in t["lineas"]:
            pa = a.data.edit_bones[H["head"]]
            nm = []
            for i in range(len(l) - 1):
                b = a.data.edit_bones.new("Pelo%d_%d" % (n0, i + 1))
                b.head, b.tail, b.parent = I @ Vector(l[i]), I @ Vector(l[i + 1]), pa
                pa = b
                nm.append(b.name)
            n0 += 1
            t["nom"].append(nm)
            NOM += nm
    bpy.ops.object.mode_set(mode="OBJECT")
    a.hide_set(vis)
    for n in NOM:
        a.data.bones[n]["vrm_fisica"] = "PELO"
        a.data.bones[n].use_deform = True
    idx = {n: i for i, n in enumerate(NOM)}
    W = np.zeros((m, len(NOM)))
    for t in R:
        j = t["idx"]
        q = pu[j]
        zz = t["zz"]
        y = np.clip((zz[0] - q[:, 2]) / (zz[0] - zz[-1]) * (len(zz) - 1), 0, len(zz) - 1)
        k = np.clip(y / 0.6, 0, 1)
        k = k * k * (3 - 2 * k)  # el nacimiento sigue en la cabeza
        x = np.clip(y - 0.5, 0, len(zz) - 2)
        i0 = np.minimum(np.floor(x).astype(int), len(zz) - 2)
        f = x - i0
        v = q[:, :2] - t["cen"][:2]
        an = (np.arctan2(v[:, 1], v[:, 0]) - t["me"] + math.pi) % (2 * math.pi) - math.pi
        ce = t["ce"]
        g = np.interp(an, ce, np.arange(len(ce))) if len(ce) > 1 else np.zeros(len(j))
        c0 = np.minimum(np.floor(g).astype(int), len(ce) - 1)
        fc = g - c0
        for dc, wc in ((0, 1 - fc), (1, fc)):
            for ds, ws in ((0, 1 - f), (1, f)):
                cc, ss = np.minimum(c0 + dc, len(ce) - 1), np.minimum(i0 + ds, len(zz) - 2)
                for e in range(len(j)):
                    W[j[e], idx[t["nom"][cc[e]][ss[e]]]] += k[e] * wc[e] * ws[e]
    k = 0
    for o in L:
        n = len(o.data.vertices)
        w = W[u[k : k + n]]
        k += n
        if es_cara(o):
            continue
        to = w.sum(1)
        q = np.flatnonzero(to > 1e-3)
        if not len(q):
            continue
        GR = {g.index: g for g in o.vertex_groups if g.name in a.data.bones}
        for i in q.tolist():  # lo que ya habia se encoge para dejarle sitio
            v = [(GR[g.group], g.weight) for g in o.data.vertices[i].groups if g.group in GR]
            s_ = sum(x for _, x in v) or 1
            for g, x in v:
                g.add([i], x / s_ * (1 - float(to[i])), "REPLACE")
        for b in np.flatnonzero(w.max(0) > 1e-3):
            g = o.vertex_groups.new(name=NOM[b])
            x = np.round(w[:, b], 3)
            for val in np.unique(x[x > 0]):
                g.add(np.flatnonzero(x == val).tolist(), float(val), "REPLACE")
    c.view_layer.update()
    return sum(len(t["nom"]) for t in R), False


def dudas(L):
    """antes de calcular: el modelo es muy pesado, o su pose no sirve para adivinar los huesos?"""
    T = []
    n = sum(len(o.data.vertices) for o in L)
    if n > 250000:
        g = sorted(L, key=lambda o: -len(o.data.vertices))[:3]
        T.append(
            traduce(
                "Es muy pesado (%d mil puntos) y Blender puede quedarse sin responder unos %d minutos. Lo que más pesa: %s. Redúcelo con el modificador Decimate"
            )
            % (
                n // 1000,
                max(1, round(n * 1.6e-4 / 60)),
                ", ".join(traduce("%s (%d mil)") % (o.name, len(o.data.vertices) // 1000) for o in g),
            )
        )
    P = nube(L, tope=40000)[:40000]
    if n <= 250000:  # una cola a un lado no es una pose torcida
        Z = piezas(L)
        if Z["cola"].any():
            P = nube(L, tope=40000, fuera=Z["cola"][Z["u"]])[:40000]
    g = orientar(P)
    P = P @ giro_eje("z", math.degrees(g)).T
    z0, H = P[:, 2].min(), np.ptp(P[:, 2])
    b = P[(P[:, 2] > z0 + 0.03 * H) & (P[:, 2] < z0 + 0.15 * H)][:, 0]
    a, d = np.percentile(b, [2, 98]) if len(b) > 9 else (0, H)
    rg = np.random.default_rng(2)
    A, B = P[rg.choice(len(P), 1200)], P[rg.choice(len(P), 8000)]
    e = min(
        np.mean([np.sqrt(((B - x) ** 2).sum(1).min()) for x in A * [-1, 1, 1] + [2 * m, 0, 0]])
        for m in ((a + d) / 2, np.median(P[:, 0]))
    )
    print("POSE pies %.3f asimetria %.4f" % ((d - a) / H, e / H))
    if (d - a) < 0.07 * H or e > 0.013 * H:
        T.append(
            traduce(
                "Su pose no sirve para crear el esqueleto: un lado del cuerpo no se parece al otro. Tiene que estar de pie, en T o en A, con los dos pies en el suelo"
            )
        )
    return T


def crear_esqueleto(c, L, nombre):
    if c.object and c.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    from mathutils import Matrix

    for o in L:
        if o.data.users > 1:
            o.data = o.data.copy()
        M = o.matrix_world.copy()
        o.parent = None
        o.data.transform(M, shape_keys=True)
        if M.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world = Matrix()
    P = nube(L)
    al = np.ptp(P[:, 2])
    if not 0.3 < al < 4:
        k = 1.5 / al
        avisar(traduce("El modelo medía %.2f m: lo escalé a 1.50 m") % al)
        for o in L:
            o.data.transform(Matrix.Scale(k, 4), shape_keys=True)
        P = P * k
    g = orientar(P)
    if g:
        avisar(traduce("No miraba al frente: lo giré %d grados") % round(math.degrees(g) % 360))
        for o in L:
            o.data.transform(Matrix.Rotation(g, 4, "Z"), shape_keys=True)
        P = nube(L)
    Z = piezas(L)
    ojos = []
    cv = (Z["capa"] | Z["cola"])[Z["u"]]
    if cv.any():
        print("CAPA", int(Z["capa"].sum()), "puntos, COLA", int(Z["cola"].sum()))
        P = nube(L, fuera=cv)
    centro = lambda: [
        (l, (q.min(0) + q.max(0)) / 2 + [0, np.ptp(q[:, 2]) * 0.4, 0]) for l, j in buscar_ojos(Z).items() for q in [Z["pu"][j]]
    ]
    ojos = centro()
    try:
        Q = nube(L, pelo=False, fuera=cv)
    except ValueError:
        Q = P
    if np.ptp(Q[:, 2]) < 0.75 * np.ptp(P[:, 2]):
        Q = P
    J = adivinar_huesos(Q, ojos if len(ojos) == 2 else (), Z["V"][~Z["pelo"][Z["u"]] & ~cv], Z)
    if ojos and ojos[0][1][2] < J["head"][2]:  # eso no eran ojos (hebillas, botones): busca otra vez, solo en la cabeza
        Z["zcab"] = J["head"][2]
        J.pop("leftEye", None)
        J.pop("rightEye", None)
        ojos = centro()
        J.update({l + "Eye": np.asarray(c_) for l, c_ in ojos} if len(ojos) == 2 else {})
    a = poner_esqueleto(J, nombre)
    c.view_layer.update()
    if c.scene.vrm_uni.colgantes:
        n = poner_colgantes(L, a)
        if n:
            print("COLGANTES", n)
    c.view_layer.update()
    pesar(L, a)
    c.view_layer.update()
    if a.get("vrm_melena"):
        del a["vrm_melena"]
        hu = {AL.get(pelar(b.name)[1]): b.name for b in a.data.bones if not pelar(b.name)[0] and b.get("vrm_fisica") not in TIPOS}
        print("MELENA", poner_pelo(c, a, L, {k: v for k, v in hu.items() if k}), "cadenas")
    return a


# =============================== CARA AUTOMATICA (parpadeo y boca) ===============================
VOC = {
    "A": (1.0, -0.05, 0.12),
    "I": (0.3, 0.22, 0.02),
    "U": (0.38, -0.45, 0.05),
    "E": (0.55, 0.1, 0.06),
    "O": (0.8, -0.3, 0.1),
}  # cuanto abre, cuanto se ensancha, cuanto sube el labio de arriba


def _hsv(c):
    c = np.asarray(c, float)[..., :3]
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    dd = np.where(d > 1e-6, d, 1)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) / 6
    return np.where(d > 1e-6, h, 0), np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


class Mapa:
    """la cara vista de frente: que hay en cada punto, de que color y a que profundidad"""

    def __init__(s, L, Z, R, z0, z1, x0, an, N=200):
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree

        s.P = Z["pu"] @ R.T
        s.Z = Z
        T = []
        UV = []
        MA = []
        k = 0
        s.mats = []
        s.ims = {}
        s.L = L
        for o in L:
            me = o.data
            me.calc_loop_triangles()
            n = len(me.loop_triangles)
            t = np.empty(n * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            l = np.empty(n * 3, np.int32)
            me.loop_triangles.foreach_get("loops", l)
            mi = np.empty(n, np.int32)
            me.loop_triangles.foreach_get("material_index", mi)
            T.append(Z["u"][t.reshape(-1, 3) + k])
            k += len(me.vertices)
            base = len(s.mats)
            s.mats += [x.material for x in o.material_slots] or [None]
            MA.append(base + np.minimum(mi, max(len(o.material_slots), 1) - 1))
            q = np.zeros((len(me.loops), 2), np.float32)
            if me.uv_layers:
                a = next((u for u in me.uv_layers if u.active_render), me.uv_layers[0])
                z = np.empty(len(me.loops) * 2, np.float32)
                a.uv.foreach_get("vector", z)
                q = z.reshape(-1, 2)
            UV.append(q[l].reshape(-1, 3, 2))
        s.T = np.concatenate(T)
        s.UV = np.concatenate(UV)
        s.MA = np.concatenate(MA)
        s.isla = Z["isla"][s.T[:, 0]]
        s.pelo = Z["pelo"][s.T].mean(1) > 0.5
        s.arbol = BVHTree.FromPolygons([tuple(x) for x in s.P], [tuple(int(i) for i in x) for x in s.T], all_triangles=True)
        s.V = Vector
        s.H = Z["H"]
        s.x0 = x0
        s.N = N
        s.xs = np.linspace(x0 - an, x0 + an, N)
        s.zs = np.linspace(z0, z1, N)
        s.yf = s.P[:, 1].min() - 0.1 * s.H

    def golpes(s, x, z, n=5, hondo=0.12):
        """todo lo que atraviesa un rayo desde el frente: [(triangulo, y)]"""
        R = []
        o = s.V((x, s.yf, z))
        d = s.V((0, 1, 0))
        y0 = None
        for _ in range(n):
            c, _n, i, _d = s.arbol.ray_cast(o, d, 9 * s.H)
            if c is None or (y0 is not None and c.y > y0 + hondo * s.H):
                break
            y0 = c.y if y0 is None else y0
            R.append((i, c.y))
            o = s.V((x, c.y + 2e-5 * s.H, z))
        return R

    def imagen(s, m):
        k = m.name if m else ""
        if k not in s.ims:
            r = mirar_material(m, False) if m else {"img": None, "color": [0.8] * 3}
            im = r["img"]
            if im and im.size[0]:
                a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                im.pixels.foreach_get(a)
                s.ims[k] = (a.reshape(im.size[1], im.size[0], 4), im, None)
            else:
                s.ims[k] = (None, None, np.array(r["color"] + [1.0]))
        return s.ims[k]

    def texel(s, i, x, z):
        a, b, c = s.P[s.T[i]][:, [0, 2]]
        M = np.array([b - a, c - a]).T
        dt = np.linalg.det(M)
        w = np.linalg.solve(M, np.array([x, z]) - a) if abs(dt) > 1e-14 else np.array([0.33, 0.33])
        u = s.UV[i][0] * (1 - w.sum()) + s.UV[i][1] * w[0] + s.UV[i][2] * w[1]
        I, im, co = s.imagen(s.mats[s.MA[i]])
        if I is None:
            return co, None
        h, w_ = I.shape[:2]
        px = int(math.floor(u[0] * w_)) % w_
        py = int(math.floor(u[1] * h)) % h
        return I[py, px], (px, py)


def _piel(px):
    """color de piel: lo mas repetido entre los tonos calidos y claros"""
    h, s, v = _hsv(px)
    ok = (v > 0.45) & (s > 0.08) & (s < 0.75) & ((h < 0.14) | (h > 0.94))
    q = px[ok] if ok.sum() > 0.12 * len(px) else px
    b = np.round(q[:, :3] * 10).astype(int)
    u, i, n = np.unique(b, axis=0, return_inverse=True, return_counts=True)
    return np.median(q[i.ravel() == n.argmax()], axis=0)[:3]


def _raro(c, piel):
    """pixeles que no son piel (ni su sombra)"""
    h, s, v = _hsv(c)
    hp, sp, vp = _hsv(piel)
    dh = np.abs((h - hp + 0.5) % 1 - 0.5)
    return ((dh > 0.075) & (s > 0.12)) | (s < 0.42 * sp) | (v < 0.46 * vp) | ((s > 1.55 * sp) & (v < 0.76 * vp))


def _manchas(M):
    """componentes conexas de una mascara"""
    lab = np.zeros(M.shape, int)
    n = 0
    R = []
    for i, j in np.argwhere(M):
        if lab[i, j]:
            continue
        n += 1
        pila = [(i, j)]
        lab[i, j] = n
        Q = []
        while pila:
            a, b = pila.pop()
            Q.append((a, b))
            for c, d in (
                (a + 1, b),
                (a - 1, b),
                (a, b + 1),
                (a, b - 1),
                (a + 1, b + 1),
                (a - 1, b - 1),
                (a + 1, b - 1),
                (a - 1, b + 1),
            ):
                if 0 <= c < M.shape[0] and 0 <= d < M.shape[1] and M[c, d] and not lab[c, d]:
                    lab[c, d] = n
                    pila.append((c, d))
        R.append(np.array(Q))
    return R


def liso(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def casillas_de_cara(I, op, U, X, nc, nf, c0, f0):
    """hojas donde cada casilla es la cara completa -> {gesto: casilla}, o None si no es de ese tipo
    U, X: UV (v hacia abajo) y posicion de cada esquina de la malla"""
    h_, w_ = op.shape
    ch, cw = h_ // nf, w_ // nc
    st = max(1, round(max(ch, cw) / 260))
    lo, hi = U.min(0), U.max(0)
    x0, x1 = int((lo[0] * nc - c0) * cw), int((hi[0] * nc - c0) * cw)
    y0, y1 = int((lo[1] * nf - f0) * ch), int((hi[1] * nf - f0) * ch)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(cw, x1), min(ch, y1)
    if x1 - x0 < 0.3 * cw or y1 - y0 < 8:
        return None
    T = []
    for f in range(nf):
        for c in range(nc):
            q = I[f * ch + y0 : f * ch + y1 : st, c * cw + x0 : c * cw + x1 : st]
            T.append(q if q.size and (q[..., 3] > 0.5).mean() > 0.35 else None)
    van = [i for i, t in enumerate(T) if t is not None]
    b = f0 * nc + c0
    if len(van) < 3 or b not in van:
        return None
    S = np.stack([T[i] for i in van])
    A = S[..., 3] > 0.5
    med = np.median(S, 0)
    # las casillas son la misma cara con pocos cambios
    if np.mean(np.abs(S - med).max(-1) > 0.12) > 0.22 or (med[..., 3] > 0.5).mean() < 0.45:
        return None
    R = {}
    H, W = A.shape[1:]
    # ojos: huecos transparentes por donde se ve la pupila
    hu = np.zeros(A.shape, bool)
    for k in range(len(van)):
        for z in _manchas(~A[k]):
            if z[:, 0].min() > 0 and z[:, 1].min() > 0 and z[:, 0].max() < H - 1 and z[:, 1].max() < W - 1 and len(z) > 6:
                hu[k][z[:, 0], z[:, 1]] = True
    mx = W / 2
    ar = np.stack([hu[:, :, : int(mx)].sum((1, 2)), hu[:, :, int(mx) :].sum((1, 2))], 1).astype(float)
    re_ = np.median(ar, 0)
    if re_.min() > 0.012 * H * W:
        n = ar / re_
        inv = np.cov(U[:, 0], X[:, 0])[0, 1] < 0  # si la hoja esta en espejo sobre la cara
        iz, de = (n[:, 0], n[:, 1]) if inv else (n[:, 1], n[:, 0])  # la izquierda del personaje esta a la derecha del dibujo
        for g, m in (
            ("blink", (iz < 0.2) & (de < 0.2)),
            ("blink_l", (iz < 0.2) & (de > 0.6)),
            ("blink_r", (de < 0.2) & (iz > 0.6)),
        ):
            if m.any():
                R[g] = van[int(np.flatnonzero(m)[0])]
        return R
    # boca: la zona de abajo que cambia entre casillas
    di = (np.abs(S[..., :3] - med[..., :3]).max(-1) > 0.16) & A
    zo = di.any(0)
    zo[:, : int(0.2 * W)] = zo[:, int(0.8 * W) :] = False
    if zo.sum() < 6:
        return R
    f_, c_ = np.nonzero(zo)
    caja = slice(f_.min(), f_.max() + 1), slice(c_.min(), c_.max() + 1)
    E = []
    for k in range(len(van)):
        z = max(_manchas(di[k][caja]), key=len, default=np.zeros((0, 2), int))
        al, an = (np.ptp(z[:, 0]) + 1, np.ptp(z[:, 1]) + 1) if len(z) else (0, 1)
        E.append((len(z) / max(1, zo.sum()), al / an, al, z))
    ab = [k for k, e in enumerate(E) if e[1] > 0.6 and e[0] > 0.15 and e[2] > 0.05 * H]
    if ab:  # la boca esta donde se abre: lo demas que cambie (lagrimas, curitas) no cuenta para la sonrisa
        z = E[max(ab, key=lambda k: E[k][0])][3] + [caja[0].start, caja[1].start]
        a_, b_ = z.min(0), z.max(0)
        m_ = max(b_ - a_)
        ce = (a_ + b_) / 2
        caja = (
            slice(max(0, int(ce[0] - 0.9 * m_)), int(ce[0] + 0.9 * m_) + 1),
            slice(max(0, int(ce[1] - 1.5 * m_)), int(ce[1] + 1.5 * m_) + 1),
        )
    for k in range(len(van)):
        q = S[k][caja]
        os_ = np.argwhere((q[..., :3].max(-1) < 0.45) & (q[..., 3] > 0.5))
        cu = 0.0
        if len(os_) > 5 and np.ptp(os_[:, 1]) > 4:
            x = os_[:, 1]
            ce = np.abs(x - x.mean()) < 0.18 * np.ptp(x)
            ex = np.abs(x - (x.min() + x.max()) / 2) > 0.36 * np.ptp(x)
            cu = float(os_[ce][:, 0].mean() - os_[ex][:, 0].mean()) if ce.any() and ex.any() else 0.0
        E[k] = (*E[k][:3], cu)
    if ab:
        a = max(ab, key=lambda k: E[k][0])
        o = max(ab, key=lambda k: E[k][1])
        ch_ = min(ab, key=lambda k: E[k][0])
        R.update(a=van[a], i=van[ch_], u=van[ch_], e=van[a], o=van[o])
    ce = [k for k in range(len(van)) if k not in ab]
    if ce:
        s_ = max(ce, key=lambda k: E[k][3])
        if E[s_][3] > 0.02 * H and E[s_][3] > np.median([E[k][3] for k in ce]) + 0.015 * H:
            R["joy"] = van[s_]
    print("HOJA de caras", nc, "x", nf, R, "curva", [round(e[3], 1) for e in E], "alto", H)
    return R


def de_malla(L, Z, o):
    """puntos (ya soldados) de una malla dentro de Z"""
    k = 0
    for x in L:
        if x == o:
            return Z["u"][k : k + len(x.data.vertices)]
        k += len(x.data.vertices)
    return Z["u"][:0]


def medir_dibujo(b, g):
    """forma de un dibujo de boca u ojo.   b: donde hay pintura, g: colores.   Solo la mancha principal: la sombrita no cuenta"""
    st = max(2, round(max(b.shape) / 110))  # hojas enormes: con una de cada tantas basta
    z = max(_manchas(b[::st, ::st]), key=len, default=np.zeros((0, 2), int))
    if len(z) < 6:
        return None
    z = z * st
    hh, ss, vv = _hsv(g[z[:, 0], z[:, 1], :3])
    x = z[:, 1]
    cen = z[np.abs(x - x.mean()) < 0.12 * np.ptp(x) + 1][:, 0].mean()
    ext = z[np.abs(x - x.mean()) > 0.36 * np.ptp(x)][:, 0].mean()
    return dict(
        al=np.ptp(z[:, 0]) / b.shape[0],
        an=np.ptp(z[:, 1]) / b.shape[1],
        area=len(z) * st * st / b.size,
        curva=(cen - ext) / b.shape[0],
        blanco=float(((ss < 0.15) & (vv > 0.8)).mean()),
        oscuro=float((vv < 0.3).mean()),
    )


def elegir_bocas(D, n, E, info):
    """que dibujo es cada vocal, por su forma"""
    lleno = lambda d: d["area"] / max(d["al"] * d["an"], 1e-6) > 0.5  # una linea con colmillo es alta, pero no esta abierta
    ab = [i for i, d in enumerate(D) if d and d["al"] > 0.1 and d["al"] > 0.22 * d["an"] and lleno(d)]
    op_ = [i for i in ab if D[i]["blanco"] < 0.35] or ab
    ce = [i for i, d in enumerate(D) if d and i not in ab]
    if op_:
        A = max(op_, key=lambda i: D[i]["area"])
        resto = [i for i in op_ if i != A] or [A]
        Uu = min(resto, key=lambda i: D[i]["area"])
        r1 = [i for i in resto if i != Uu] or resto
        O_ = max(r1, key=lambda i: D[i]["al"] / max(D[i]["an"], 0.01))
        r2 = [i for i in r1 if i != O_] or r1
        Ee = max(r2, key=lambda i: D[i]["an"] / max(D[i]["al"], 0.01))
        di = [i for i in ab if D[i]["blanco"] >= 0.35]
        Ii = max(di, key=lambda i: D[i]["an"]) if di else Ee
        an_ = sorted((i for i in r2 if D[i]["an"] > 1.2 * D[i]["al"]), key=lambda i: D[i]["al"] / D[i]["an"])
        if len(an_) > 3:  # hay de donde escoger: la I es la mas estirada y la E una intermedia
            Ii, Ee = an_[0], an_[len(an_) // 2]
        for k_, i in (("a", A), ("i", Ii), ("u", Uu), ("e", Ee), ("o", O_)):
            E[k_] = [n(i)]
        info.append(traduce("boca con sus propios dibujos"))
    ri = [i for i in ce if D[i]["curva"] > 0.012]
    tr = [i for i in ce if D[i]["curva"] < -0.012]
    if ri:
        E.setdefault("joy", []).append(n(max(ri, key=lambda i: D[i]["curva"])))
    if tr:
        E.setdefault("sorrow", []).append(n(min(tr, key=lambda i: D[i]["curva"])))


def hojas_de_cara(L, Z, P, ca, x0, hc, H, a, quiero=("ojos", "boca"), ver=False):
    """ojos y bocas que vienen dibujados en una hoja con transparencia: arma los controladores y elige que dibujo es cada gesto"""
    C = []
    k = 0
    uso = {}  # {imagen: [cajas de UV de cada malla y material]}: una hoja que tambien viste al resto del cuerpo no es de gestos
    for o in L:
        if not o.data.uv_layers:
            continue
        x = next((x for x in o.data.uv_layers if x.active_render), o.data.uv_layers[0])
        q = np.empty(len(o.data.loops) * 2, np.float32)
        x.uv.foreach_get("vector", q)
        q = q.reshape(-1, 2)
        for mi, sl in enumerate(o.material_slots):
            im = mirar_material(sl.material, False)["img"] if sl.material else None
            lo = [l for p in o.data.polygons if p.material_index == mi for l in p.loop_indices] if im else []
            if lo:
                uso.setdefault(im.name, []).append((q[lo].min(0), q[lo].max(0), o.name))
    for o in L:
        me = o.data
        u = Z["u"][k : k + len(me.vertices)]
        k += len(me.vertices)
        if not me.uv_layers:
            continue
        uv = next((x for x in me.uv_layers if x.active_render), me.uv_layers[0])
        q = np.empty(len(me.loops) * 2, np.float32)
        uv.uv.foreach_get("vector", q)
        q = q.reshape(-1, 2)
        for mi, sl in enumerate(o.material_slots):
            m = sl.material
            if not m:
                continue
            po = [p for p in me.polygons if p.material_index == mi]
            if not po or len(po) > 1500 or not all(ca[u[v]] for p in po[:40] for v in p.vertices):
                continue
            r = mirar_material(m, False)
            im = r["img"]
            if not im or r["mapa"] or not im.size[0] or im.channels < 4:
                continue
            I = np.empty(im.size[0] * im.size[1] * 4, np.float32)
            im.pixels.foreach_get(I)
            I = I.reshape(im.size[1], im.size[0], 4)[::-1]
            op = I[..., 3] > 0.5
            if op.mean() > 0.75:
                continue
            for lado in (("left", 1), ("right", -1), ("centro", 0)):
                ps = [
                    p
                    for p in po
                    if (lambda x: (x * lado[1] > 0.012 * H) if lado[1] else abs(x) <= 0.05 * H)(
                        np.mean([P[u[v]][0] for v in p.vertices]) - x0
                    )
                ]
                if not ps or (not lado[1] and abs(np.mean([P[u[v]][0] for p in ps for v in p.vertices]) - x0) > 0.012 * H):
                    continue
                U = np.array([q[l] for p in ps for l in p.loop_indices])
                U = np.stack([U[:, 0], 1 - U[:, 1]], 1)
                lo, hi = U.min(0), U.max(0)
                t = hi - lo
                if min(t) < 0.02 or (t[0] > 0.6 and t[1] > 0.6):
                    continue

                def cortes(eje, tam, a0, a1):
                    b = max(1, int(round(1 / tam)))
                    n = op.shape[eje]
                    f = op.mean(1 - eje)
                    X = [k_ for k_ in range(max(1, min(b - 2, int(0.6 / tam))), b + 2) if k_ * tam < 1.12]
                    # el pedazo que usa la malla cabe entero en una casilla
                    X = [k_ for k_ in X if math.floor(a0 * k_ + 0.06) == math.floor(a1 * k_ - 0.06)] or X or [1]

                    def igual(k_):  # las casillas de una hoja se parecen entre si
                        if k_ < 2:
                            return 1.0
                        w = n // k_
                        ch = np.take(I, np.arange(0, w * k_, max(1, w // 48)), axis=eje)
                        ch = ch[:: max(1, h_ // 64)] if eje == 1 else ch[:, :: max(1, w_ // 64)]
                        ch = ch if eje == 1 else ch.swapaxes(0, 1)
                        m_ = ch.shape[1] // k_
                        T_ = np.stack([ch[:, i * m_ : (i + 1) * m_] for i in range(k_)])
                        return float(np.abs(T_ - np.median(T_, 0)).mean())

                    return min(
                        X,
                        key=lambda k_: (
                            round(np.mean([f[min(n - 1, int(round(n * i / k_)))] for i in range(1, k_)]) if k_ > 1 else 0, 2),
                            round(igual(k_), 2),
                            abs(k_ - 1 / tam),
                        ),
                    )

                h_, w_ = op.shape
                nc, nf = cortes(1, t[0], lo[0], hi[0]), cortes(0, t[1], lo[1], hi[1])
                if nc * nf < 3 or nc * nf > 64:
                    continue
                ce = (lo + hi) / 2
                c0, f0 = int(math.floor(ce[0] * nc)), int(math.floor(ce[1] * nf))
                if (
                    math.floor(lo[0] * nc + 0.12) != c0
                    or math.floor(hi[0] * nc - 0.12) != c0
                    or math.floor(lo[1] * nf + 0.12) != f0
                    or math.floor(hi[1] * nf - 0.12) != f0
                ):
                    continue  # la malla usa pedazos de varias casillas: no es una hoja de gestos
                otras = {
                    n
                    for a_, b_, n in uso.get(im.name, [])
                    if n != o.name and (b_[0] - a_[0] > 1.25 / nc or b_[1] - a_[1] > 1.25 / nf)
                }
                if otras or len({n for _a, _b, n in uso.get(im.name, [])}) > 8:
                    continue  # esta imagen tambien es la textura de otras partes
                cu = casillas_de_cara(I, op, U, np.array([P[u[v]] for p in ps for v in p.vertices]), nc, nf, c0, f0)
                if cu is not None:
                    C.append(
                        dict(
                            o=o,
                            m=m,
                            ps=[p.index for p in ps],
                            lado=lado[0],
                            nc=nc,
                            nf=nf,
                            base=(f0, c0),
                            D=[],
                            cara=cu,
                            ancho=float(np.ptp([P[u[v]][0] for p in ps for v in p.vertices])),
                            pos=np.mean([P[u[v]] for p in ps for v in p.vertices], axis=0),
                            im=im,
                            uv=uv.name,
                        )
                    )
                    continue
                D = []
                for f in range(nf):
                    for c in range(nc):
                        s_ = slice(int(h_ * f / nf), int(h_ * (f + 1) / nf)), slice(int(w_ * c / nc), int(w_ * (c + 1) / nc))
                        b = op[s_]
                        g = I[s_]
                        D.append(medir_dibujo(b, g))
                if sum(x is not None for x in D) < 3 or not (0 <= c0 < nc and 0 <= f0 < nf):
                    continue
                ys = np.mean([P[u[v]] for p in ps for v in p.vertices], axis=0)
                C.append(
                    dict(
                        o=o,
                        m=m,
                        ps=[p.index for p in ps],
                        lado=lado[0],
                        nc=nc,
                        nf=nf,
                        base=(f0, c0),
                        D=D,
                        pos=ys,
                        im=im,
                        uv=uv.name,
                    )
                )
    CU = sorted((c for c in C if "cara" in c), key=lambda c: -c["ancho"])
    C = [c for c in C if "cara" not in c]
    ojL = next((c for c in C if c["lado"] == "left"), None)
    ojR = next((c for c in C if c["lado"] == "right" and ojL and abs(c["pos"][2] - ojL["pos"][2]) < 0.02 * H), None)
    bo = next((c for c in C if c["lado"] == "centro" and (not ojL or c["pos"][2] < ojL["pos"][2] - 0.01 * H)), None)
    E = {}
    info = []

    def armar(c, nom):
        c["nom"] = nom
        if ver:
            return
        px, py = c["im"].size[0] / c["nc"], c["im"].size[1] / c["nf"]
        f0, c0 = c["base"]
        me = c["o"].data
        l_ = me.uv_layers[c["uv"]]
        for p in c["ps"]:
            for l in me.polygons[p].loop_indices:
                w = l_.uv[l].vector
                l_.uv[l].vector = (w[0] - c0 / c["nc"], w[1] + f0 / c["nf"])
        crear_hoja(c["o"], c["ps"], a, nom, px, py, c["nc"], c["nc"] * c["nf"])
        a[nom] = f0 * c["nc"] + c0
        c["nom"] = nom

    if ojL and ojR and "ojos" in quiero:

        def elige(c):
            D = c["D"]
            b = D[c["base"][0] * c["nc"] + c["base"][1]] or max((d for d in D if d), key=lambda d: d["area"])
            ce = [i for i, d in enumerate(D) if d and d["al"] < 0.5 * b["al"] and d["area"] < 0.45 * b["area"]]
            R = {}
            if ce:
                R["blink"] = max(ce, key=lambda i: D[i]["curva"])
                ri = min(ce, key=lambda i: D[i]["curva"])
                if D[ri]["curva"] < -0.01 and ri != R["blink"]:
                    R["joy"] = ri
            return R

        el = [elige(c) for c in (ojL, ojR)]
        if all("blink" in x for x in el):  # sin un ojo cerrado en la hoja no hay nada que elegir: se deja como esta
            for c, n in ((ojL, traduce("Ojo izq")), (ojR, traduce("Ojo der"))):
                armar(c, n)
        else:
            el = [{}, {}]
        for c, l, x in ((ojL, "blink_l", el[0]), (ojR, "blink_r", el[1])):
            for k_, i in x.items():
                n = "%s %d" % (c["nom"], i + 1)
                if k_ == "blink":
                    E[l] = [n]
                E.setdefault(k_, []).append(n)
        if "blink" in E:
            info.append(traduce("ojos con sus propios dibujos"))
    # hojas donde cada casilla es la cara entera: una malla para los ojos y otra para la boca, o una sola
    for q, ks in (("ojos", ("blink", "blink_l", "blink_r")), ("boca", ("a", "i", "u", "e", "o", "joy", "sorrow"))):
        c = next((c for c in CU if any(k_ in c["cara"] for k_ in ks)), None)
        if not c or q not in quiero or any(k_ in E for k_ in ks[:1]):
            continue
        if "nom" not in c:
            armar(c, traduce("Ojos %d" if q == "ojos" else "Boca %d")[:-3])
        for k_ in ks:
            if k_ in c["cara"]:
                E.setdefault(k_, []).append("%s %d" % (c["nom"], c["cara"][k_] + 1))
        info.append(traduce("ojos con sus propios dibujos") if q == "ojos" else traduce("boca con sus propios dibujos"))
    if bo and "boca" in quiero and "a" not in E and len([d for d in bo["D"] if d]) > 2:
        armar(bo, traduce("Boca %d")[:-3])
        elegir_bocas(bo["D"], lambda i: traduce("Boca %d") % (i + 1), E, info)
    if "boca" in quiero and "a" not in E:  # dibujos que el modelo cambia con un control propio
        for o in L:
            for w, nom, (u0, v0), G in controles_uv(o):
                if "%s 1" % nom not in caritas([(o, "")]) or not o.data.uv_layers:
                    continue
                q = P[de_malla(L, Z, o)]
                if abs(q[:, 0].mean() - x0) > 0.012 * H or not ca[de_malla(L, Z, o)].all():
                    continue
                im = mirar_material(o.material_slots[0].material, False)["img"]
                if not im or not im.size[0] or im.channels < 4:
                    continue
                I = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                im.pixels.foreach_get(I)
                I = I.reshape(im.size[1], im.size[0], 4)
                uv = np.array([x.uv[:] for x in next((x for x in o.data.uv_layers if x.active_render), o.data.uv_layers[0]).data])
                lo, hi = uv.min(0), uv.max(0)
                T_ = []
                for u, v in G:
                    a_, b_ = (lo + (u, v)) * im.size, (hi + (u, v)) * im.size
                    g = I[max(0, int(a_[1])) : max(0, int(b_[1])), max(0, int(a_[0])) : max(0, int(b_[0]))][::-1]
                    T_.append(g if min(g.shape[:2]) > 4 else None)
                T2 = [g for g in T_ if g is not None]
                if len(T2) < 3:
                    continue
                op = [g[..., 3] > 0.5 for g in T2]
                if np.mean([x.mean() for x in op]) > 0.7:  # el dibujo trae la piel pintada detras: esa no cuenta
                    k8 = lambda n: max(1, n // 8)
                    bo_ = [
                        np.concatenate(
                            [g[k8(len(g)) : 2 * k8(len(g))].reshape(-1, 4), g[-2 * k8(len(g)) : -k8(len(g))].reshape(-1, 4)]
                        )
                        for g in T2
                    ]
                    bo_ = np.concatenate(bo_)
                    piel = np.median(bo_[bo_[:, 3] > 0.5][:, :3], axis=0)
                    ver_ = lambda g: (g[..., 3] > 0.5) & (np.abs(g[..., :3] - piel).max(-1) > 0.17)
                else:
                    ver_ = lambda g: g[..., 3] > 0.5
                D = [None if g is None else medir_dibujo(ver_(g), g) for g in T_]
                if len([d for d in D if d]) > 2:
                    elegir_bocas(D, lambda i: "%s %d" % (nom, i + 1), E, info)
    return E, info


def pestanas(Z, P, ca, X, U_, A_, al, iris, H):
    """piezas finas pegadas al borde de arriba del ojo (pestanas y pliegue) -> puntos.   La ceja y las de abajo no"""
    w = np.ptp(X)
    I = set() if iris is None else set(Z["isla"][iris])
    R = []
    for c in np.unique(Z["isla"][ca & (np.abs(P[:, 0] - X.mean()) < 0.7 * w)]):
        j = np.flatnonzero(Z["isla"] == c)
        q = P[j]
        lo, hi = q.min(0), q.max(0)
        if c in I or Z["pelo"][j].any() or len(j) < 3:
            continue
        if lo[0] < X.min() - 0.35 * w or hi[0] > X.max() + 0.35 * w or hi[2] - lo[2] > 1.3 * al or hi[1] - lo[1] > 0.03 * H:
            continue
        u, b = np.interp(q[:, 0], X, U_), np.interp(q[:, 0], X, A_)
        if (q[:, 2] - u).min() > 0.3 * al or (q[:, 2] > u + 0.75 * al).any():
            continue  # la ceja
        if hi[2] < (U_.max() + A_.min()) / 2 or np.mean(np.abs(q[:, 2] - u) < np.abs(q[:, 2] - b)) < 0.5:
            continue  # la linea de abajo
        dentro = (np.abs(q[:, 0] - X.mean()) < 0.35 * w) & (q[:, 2] < u - 0.35 * al) & (q[:, 2] > b + 0.2 * al)
        if dentro.mean() > 0.12:
            continue  # brillo, iris o blanco del ojo
        R.append(j)
    if not R:
        return []
    j = np.concatenate(R)
    return j if np.ptp(P[j, 0]) > 0.6 * w else []


def crear_cara(c, a, L):
    """devuelve un resumen de lo que pudo hacer"""
    if c.object and c.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    pp = a.data.pose_position
    a.data.pose_position = "REST"
    c.view_layer.update()
    for o in [o for o in bpy.data.objects if o.get("cara_auto_malla") == a.name]:
        L = [x for x in L if x != o]
        bpy.data.objects.remove(o, do_unlink=True)
    for o in L:
        for k in list(o.get("cara_auto") or []):
            if o.data.shape_keys and k in o.data.shape_keys.key_blocks:
                o.shape_key_remove(o.data.shape_keys.key_blocks[k])
        if "cara_auto" in o:
            del o["cara_auto"]
        if o.data.shape_keys and len(o.data.shape_keys.key_blocks) == 1:
            o.shape_key_clear()
    try:
        return _crear_cara(c, a, L)
    finally:
        a.data.pose_position = pp
        c.view_layer.update()


def _crear_cara(c, a, L, ver=False):
    """ver: solo mira que tiene, no cambia nada -> {parpados, labios}"""
    Hu, cand, pad, _ = esqueleto(a, L_ := [(o, "pesos") for o in L], {}, [])
    Mw = np.array(a.matrix_world)
    W = lambda h: (Mw @ np.array([*a.data.bones[Hu[h]].head_local, 1]))[:3]
    if "head" not in Hu or "leftUpperArm" not in Hu or "rightUpperArm" not in Hu:
        raise Aviso(traduce("No encuentro la cabeza: revisa la lista de huesos"))
    ya = {p for p, n, k in expresiones(claves(L_), {}) if k}
    lat = W("leftUpperArm") - W("rightUpperArm")
    g = -math.atan2(lat[1], lat[0])
    R = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    hc = R @ W("head")
    # solo lo que mueve la cabeza
    Z = piezas(L)
    H = Z["H"]
    P = Z["pu"] @ R.T
    ca = np.zeros(Z["m"], bool)
    k = 0
    for o in L:
        ids = {
            g_.index for g_ in o.vertex_groups if g_.name == Hu["head"] or (g_.name in pad and _baja_de(g_.name, Hu["head"], pad))
        }
        for v in o.data.vertices:
            if sum(x.weight for x in v.groups if x.group in ids) > 0.5:
                ca[Z["u"][k + v.index]] = True
        k += len(o.data.vertices)
    if ca.sum() < 20:
        raise Aviso(traduce("Ninguna malla sigue a la cabeza: faltan pesos"))
    pro = c.scene.vrm_uni
    qu = [
        q
        for q, si in (("ojos", pro.extra_parp or ver), ("boca", pro.extra_boca or ver))
        if si and not ya & {dict(ojos="blink", boca="a")[q]}
    ]
    if "ojos" not in qu:
        ya |= {"blink", "blink_l", "blink_r"}
    if "boca" not in qu:
        ya |= {"a", "i", "u", "e", "o"}
    HE, info = hojas_de_cara(L, Z, P, ca, hc[0], hc, H, a, qu, ver)
    if ver:
        ya |= set(HE)
    elif HE:
        a["vrm_cara"] = json.dumps(HE)
        Z = piezas(L)
        ya |= set(HE)
    elif "vrm_cara" in a and caritas(L_):
        ya |= set(json.loads(a["vrm_cara"]))
    q = P[ca]
    x0 = hc[0]
    an = min(np.percentile(np.abs(q[:, 0] - x0), 97), 0.3 * H)
    top = np.percentile(q[:, 2], 99)
    M = Mapa(L, Z, R, hc[2] - 0.035 * H, top, x0, an)
    N = M.N
    paso = M.xs[1] - M.xs[0]
    pz = M.zs[1] - M.zs[0]
    # primera pasada: que se ve de frente
    G = [[None] * N for _ in range(N)]
    CO = np.zeros((N, N, 4))
    PR = np.zeros((N, N), bool)
    es_c = ca[M.T].all(1) & ~M.pelo
    for i, z in enumerate(M.zs):
        for j, x in enumerate(M.xs):
            g_ = [t for t in M.golpes(x, z, 7) if es_c[t[0]]]
            G[i][j] = g_
            if g_:
                CO[i, j] = M.texel(g_[0][0], x, z)[0]
                PR[i, j] = True
    if PR.sum() < 200:
        raise Aviso(traduce("No veo la cara de frente"))
    cen = PR & (np.abs(M.xs - x0)[None] < 0.05 * H) & (M.zs[:, None] > hc[2]) & (M.zs[:, None] < hc[2] + 0.6 * (top - hc[2]))
    piel = _piel(CO[cen])
    vis = {}
    for i in range(0, N, 2):  # islas que tienen piel: esas son la cara
        for j in range(0, N, 2):
            for t, _y in G[i][j]:
                vis.setdefault(M.isla[t], []).append(M.texel(t, M.xs[j], M.zs[i])[0])
    cara = {k for k, v in vis.items() if (~_raro(np.array(v), piel)).mean() > 0.3}
    ojos = buscar_ojos({**Z, "pu": P, "zcab": hc[2]})
    io = set().union(*[set(Z["isla"][v]) for v in ojos.values()]) if ojos else set()
    CF = np.zeros((N, N, 4))
    YF = np.full((N, N), np.nan)
    IT = np.full((N, N), -1)
    for i in range(N):
        for j in range(N):
            h = next((t for t in G[i][j] if M.isla[t[0]] in cara or M.isla[t[0]] in io), None)
            if h:
                CF[i, j] = M.texel(h[0], M.xs[j], M.zs[i])[0]
                YF[i, j] = h[1]
                IT[i, j] = h[0]
    D = {}
    nuevos = []
    nm = lambda l: "left" if l == "l" else "right"

    def fila(z):
        return int(np.clip(round((z - M.zs[0]) / pz), 0, N - 1))

    def col(x):
        return int(np.clip(round((x - M.xs[0]) / paso), 0, N - 1))

    def frente(x, z, todo=False):
        i, j = fila(z), col(x)
        for r in range(0, 14):
            q = YF[max(0, i - r) : i + r + 1, max(0, j - r) : j + r + 1]
            if np.isfinite(q).any():
                return float(np.nanmin(q))
        return float(np.nanmin(YF))

    # ------------------------------------------------ ojos
    casco = set()

    def io_piel(X, U_):
        n_ = []
        for x, u in zip(X[3:-3:3], U_[3:-3:3]):
            for e in (0.006, 0.011):
                t = next((t for t in M.golpes(x, u + e * H, 3)), None)
                if t:
                    c_ = M.texel(t[0], x, u + e * H)[0]
                    h1, s1, _v = _hsv(c_)
                    hp = _hsv(np.array(piel))[0]
                    n_.append(s1 < 0.16 or _v < 0.3 or min(abs(h1 - hp), 1 - abs(h1 - hp)) < 0.09)
        return not n_ or np.mean(n_) > 0.45

    REG = {}  # {lado: (columnas x, z arriba, z abajo, metodo)}
    if len(ojos) == 2:
        for l, v in ojos.items():
            q = P[v]
            lo, hi = q.min(0), q.max(0)
            I = set(Z["isla"][v])
            X = []
            U_ = []
            A_ = []
            ce = (lo + hi) / 2
            for x in np.linspace(lo[0], hi[0], 25):  # por donde se asoma el ojo
                zz = [
                    z
                    for z in np.linspace(lo[2], hi[2], 41)
                    if (lambda t: t and M.isla[t[0][0]] in I)(
                        [t for t in M.golpes(x, z, 7) if M.isla[t[0]] in cara | I and not M.pelo[t[0]]]
                    )
                ]
                if len(zz) > 1:
                    X.append(x)
                    U_.append(max(zz))
                    A_.append(min(zz))
            if len(X) < 5:
                continue
            pasa = lambda c_: not bool(_raro(c_, piel)) or (_hsv(c_)[1] < 0.16 and _hsv(c_)[2] > 0.6)
            alr = [
                CO[fila(zz_), col(ce[0] + dx_)]
                for zz_ in (lo[2] - 0.008 * H, lo[2] - 0.012 * H)
                for dx_ in (-0.2 * (hi[0] - lo[0]), 0, 0.2 * (hi[0] - lo[0]))
            ]
            if np.mean([pasa(c_) for c_ in alr]) < 0.5 or len(X) < 14:
                continue  # aretes y adornos no son ojos
            tras = 0
            for x, z in ((ce[0], ce[2]), (X[8], (U_[8] + A_[8]) / 2), (X[-8], (U_[-8] + A_[-8]) / 2)):
                h_ = M.golpes(x, z, 6)
                e_ = [y for t_, y in h_ if M.isla[t_] in I]
                tras += bool(e_) and any(M.isla[t_] not in I and e_[0] - 1e-6 < y < max(e_) + 0.02 * H for t_, y in h_)
            hueco = tras < 2
            if hueco and not io_piel(X, U_):
                hueco = False
                casco.add(l)
                print("PARPADO", l, "lo de arriba no es piel: parpado nuevo")
            REG[l] = (np.array(X), np.array(U_), np.array(A_), "malla" if hueco else "encima")
    if len(REG) == 2 and any(
        v[3] == "encima" for v in REG.values()
    ):  # iris pegado sobre el blanco: el parpado debe tapar tambien el blanco
        h_, s_, v_ = _hsv(CO)
        b = PR & (s_ < 0.16) & (v_ > 0.6)
        for l, (X, U_, A_, _m) in list(REG.items()):
            s = 1 if l == "left" else -1
            b2 = b.copy()
            b2[:, (M.xs - x0) * s <= 0] = False
            for x, u, d in zip(X, U_, A_):
                b2[fila(d) : fila(u) + 1, col(x)] = True
            m = next(
                (m for m in _manchas(b2) if (np.abs(m - [fila((U_.mean() + A_.mean()) / 2), col(X.mean())]).sum(1) == 0).any()),
                None,
            )
            if m is not None and len(m) < 0.12 * N * N:
                cs = [j for j in np.unique(m[:, 1])]
                REG[l] = (
                    M.xs[cs],
                    np.array([M.zs[m[m[:, 1] == j, 0].max()] for j in cs]),
                    np.array([M.zs[m[m[:, 1] == j, 0].min()] for j in cs]),
                    "encima",
                )
    rar = np.isfinite(YF) & _raro(CF, piel)
    if len(REG) < 2:  # ojos pintados: dos manchas gemelas que no son piel
        REG = {}
        C = []
        for m in _manchas(rar & (M.zs[:, None] > hc[2] + 0.12 * (top - hc[2]))):
            w, h = (np.ptp(m[:, 1]) + 1) * paso, (np.ptp(m[:, 0]) + 1) * pz
            if len(m) > 25 and 0.018 * H < w < 0.14 * H and h > 0.35 * w and h < 2.6 * w:
                C.append((M.xs[m[:, 1]].mean(), M.zs[m[:, 0]].mean(), w, h, m))
        B = [
            (p_, q_)
            for p_ in C
            for q_ in C
            if p_[0] > x0 > q_[0]
            and abs(p_[0] + q_[0] - 2 * x0) < 0.03 * H
            and abs(p_[1] - q_[1]) < 0.02 * H
            and 0.6 < p_[2] / q_[2] < 1.7
        ]
        if B:
            p_, q_ = max(B, key=lambda b: b[0][2] * b[0][3] + b[1][2] * b[1][3])
            zu = max(M.zs[t[4][:, 0].max()] for t in (p_, q_))
            zd = min(M.zs[t[4][:, 0].min()] for t in (p_, q_))
            for l, t in (("left", p_), ("right", q_)):
                m = t[4]
                cs = np.unique(m[:, 1])
                REG[l] = (
                    M.xs[cs],
                    np.array([M.zs[m[m[:, 1] == j, 0].max()] for j in cs]),
                    np.array([M.zs[m[m[:, 1] == j, 0].min()] for j in cs]),
                    "encima",
                )
    zo = np.mean([v[2].min() for v in REG.values()]) if len(REG) == 2 else hc[2] + 0.35 * (top - hc[2])
    pro = c.scene.vrm_uni
    if len(REG) == 2 and not ya & {"blink", "blink_l"} and any(v[3] != "malla" for v in REG.values()) and not pro.parp_nuevo:
        avisar(
            traduce(
                'Este modelo no trae párpados propios: no le inventé ninguno. Si quieres probar, marca "Poner párpados nuevos encima"'
            )
        )
    elif len(REG) == 2 and not ya & {"blink", "blink_l"}:
        for l, (X, U_, A_, met) in REG.items():
            k_ = "blink_L" if l == "left" else "blink_R"
            o_ = np.argsort(X)
            X, U_, A_ = X[o_], U_[o_], A_[o_]
            al = (U_ - A_).max()
            w = np.ptp(X)
            if met == "malla":
                d = np.zeros((Z["m"], 3))
                q = np.flatnonzero(
                    ca
                    & (np.abs(P[:, 0] - X.mean()) < 0.75 * w)
                    & (P[:, 2] > A_.min() - 0.5 * al)
                    & (P[:, 2] < U_.max() + 1.1 * al)
                    & ~Z["pelo"]
                )
                I = set(Z["isla"][ojos[l]])
                yo = P[ojos[l]][:, 1]
                for v in q:
                    if Z["isla"][v] in I:
                        d[v, 1] = 0.012 * H
                        continue
                    x, y, z = P[v]
                    if y > yo.max() + 0.03 * H:
                        continue
                    pe = np.ptp(P[Z["isla"] == Z["isla"][v]], axis=0)
                    if pe[2] < 0.016 * H and pe[0] < 0.09 * H and z > U_.max() - 0.1 * al:
                        continue  # la ceja no baja
                    u, b = np.interp(x, X, U_), np.interp(x, X, A_)
                    f = liso(1 - (abs(x - X.mean()) / w - 0.5) / 0.22)
                    cie = b + 0.1 * (u - b)
                    mr = 0.95 * al
                    if cie < z < u + 0.4 * al and f > 0.02:
                        d[v, 1] = f * min(
                            0.0,
                            frente(x, b + 0.08 * (u - b))
                            - 0.0022 * H
                            - y
                            + 0.25 * max(0, min(0.01 * H, y - yo.min() + 0.004 * H)),
                        )
                    if z >= u:
                        tt = min(1.0, (z - u) / mr)
                        es_ = u + mr - cie
                        a_ = 0.6 * mr / es_
                        d[v, 2] = f * (cie + es_ * (a_ * tt + (1 - a_) * tt * tt) - z) if tt < 1 else 0.0
                    elif z > cie:
                        d[v, 2] = f * (cie - z + (z - cie) * 0.06)
                    else:
                        d[v, 2] = f * 0.1 * (u - b) * np.clip(1 - (cie - z) / (0.5 * al), 0, 1)
                D[k_] = d
            else:
                n = max(9, min(17, len(X)))
                t = np.linspace(0, 1, n)
                mg = 0.03 * w
                xs = X[0] - mg + (w + 2 * mg) * t
                ker = max(1, len(X) // 9)
                sua = lambda v: np.array([v[max(0, i - ker) : i + ker + 1].mean() for i in range(len(v))])
                ar = np.interp(xs, X, sua(U_))
                ab = np.interp(xs, X, sua(A_))
                arc = 1 - (2 * t - 1) ** 2
                ar = np.maximum(ar, ab) + 0.05 * al * arc + 0.02 * al + (0.3 * al if l in casco else 0)
                ab = ab - min(0.03 * al, 0.003 * H) * arc
                cie = ab + 0.1 * (ar - ab)
                cie = np.minimum(cie, ar)
                fr = [0, 0.25, 0.5, 0.75, 1.0]
                gr = min(0.11 * al, 0.006 * H)
                fil = []
                for f in fr:
                    fil.append([(x, frente(x, z) - 0.0035 * H, z) for x, z in zip(xs, ar + (cie - ar) * f)])
                pes = 0.35 + 0.65 * arc**0.5
                fil.append([(x, frente(x, z) - 0.0042 * H, z) for x, z in zip(xs, cie - gr * pes)])
                cer = np.array(fil)
                cer[:, :, 1] = np.minimum(
                    cer[:, :, 1], np.array([min(r[1] for r in cer[:, j]) + 0.004 * H for j in range(n)])[None]
                )
                if ojos.get(l) is not None:  # por delante del iris, aunque sobresalga
                    pe_ = P[ojos[l]]
                    for q_ in cer.reshape(-1, 3):
                        e = (np.abs(pe_[:, 0] - q_[0]) < 0.012 * H) & (np.abs(pe_[:, 2] - q_[2]) < 0.014 * H)
                        if e.any():
                            q_[1] = min(q_[1], pe_[e, 1].min() - 0.002 * H)
                abi = np.repeat(cer[:1], len(fil), 0)
                so = []
                for x, z in zip(X, U_):
                    i, j = fila(z) + 3, col(x)
                    for r in range(0, 12):
                        if i + r < N and np.isfinite(YF[i + r, j]) and not _raro(CF[i + r, j], piel):
                            so.append(CF[i + r, j, :3])
                            break
                        if i + r < N and met == "encima" and PR[i + r, j] and not len(so) and r == 11:
                            so.append(CO[i + r, j, :3])
                arr = [CO[min(N - 1, fila(z) + 4), col(x), :3] for x, z in zip(X, U_)]
                tap = 0.5 * np.median(so, axis=0) + 0.5 * piel if len(so) > len(X) * 0.3 else np.median(arr, axis=0)
                pix = np.array([CO[i, col(x), :3] for x, u, b in zip(X, U_, A_) for i in range(fila(b), fila(u) + 1)])
                pix = pix[pix.sum(1) > 0]
                osc = np.median(pix[np.argsort(pix.sum(1))[: max(3, len(pix) // 12)]], axis=0)
                dh = abs(float(_hsv(tap)[0]) - float(_hsv(np.array(piel))[0]))
                mis = min(dh, 1 - dh) < 0.06 or l in casco
                if mis and tap.sum() < 0.9 * np.sum(piel):
                    tap = np.array(piel, float)
                if osc.sum() > 0.8 * tap.sum() or (l in casco and _hsv(osc)[1] > 0.5):
                    osc = tap * 0.25
                propias = pestanas(Z, P, ca, X, U_, A_, al, ojos.get(l), H)
                if len(propias):  # las suyas bajan con el parpado: no hace falta dibujar otras
                    d = D.setdefault(k_, np.zeros((Z["m"], 3)))
                    for v in propias:
                        x, y, z = P[v]
                        u, b, c_ = np.interp(x, xs, ar), np.interp(x, xs, ab), np.interp(x, xs, cie)
                        if z >= u:
                            nz = c_ + 0.3 * (z - u)
                        else:
                            nz = min(z, c_) if z < c_ else c_ - 0.12 * (u - z)
                        d[v, 2] = nz - z
                        if z > c_:
                            d[v, 1] = min(0.0, frente(x, nz) - 0.0045 * H - y)
                    print("PESTANAS propias", l, len(propias))
                    fil, abi, cer = fil[:-1], abi[:-1], cer[:-1]
                nuevos.append(
                    dict(
                        nombre="Parpado_" + ("L" if l == "left" else "R"),
                        base=abi,
                        claves={k_: cer},
                        mats=[("Parpado", tap)] * (len(fil) - 1 - (not len(propias))) + [("Pestana", osc)] * (not len(propias)),
                    )
                )
        info.append(
            traduce("parpadeo ")
            + (traduce("moviendo sus párpados") if all(v[3] == "malla" for v in REG.values()) else traduce("con párpados nuevos"))
        )
    elif not ya & {"blink", "blink_l"}:
        avisar(traduce("No encontré los ojos, así que no hay parpadeo"))
    # ------------------------------------------------ boca
    if "a" in ya:
        pass
    else:
        es = min(0.036 * H, (REG["left"][1] - REG["left"][2]).max()) if len(REG) == 2 else 0.03 * H
        ex = abs(REG["left"][0].mean() - REG["right"][0].mean()) / 2 if len(REG) == 2 else 0.03 * H
        q = np.flatnonzero(
            ca
            & (np.abs(P[:, 0] - x0) < min(0.075 * H, 1.6 * ex))
            & (P[:, 2] < zo)
            & (P[:, 2] > hc[2] - 0.05 * H)
            & ~Z["pelo"]
            & ~np.isin(Z["isla"], list(io))
            & (P[:, 1] < np.nanmin(YF[:, np.abs(M.xs - x0) < 0.04 * H]) + 0.08 * H)
        )
        fre = np.zeros(Z["m"], bool)
        fre[q] = True
        ocu = np.zeros(Z["m"], bool)
        vec = {}
        for t in M.T:
            for i in t:
                vec.setdefault(int(i), set()).update(int(j) for j in t)
        ct = {}
        for i, t in enumerate(M.T):
            for j, v in enumerate(t):
                ct.setdefault(int(v), []).append((i, j))

        def color(v):
            i, j = ct[v][0]
            I, im, co = M.imagen(M.mats[M.MA[i]])
            if I is None:
                return co[:3]
            u = M.UV[i][j] * 0.8 + M.UV[i].mean(0) * 0.2
            return I[int(u[1] * I.shape[0]) % I.shape[0], int(u[0] * I.shape[1]) % I.shape[1], :3]

        for v in q:
            h = M.golpes(P[v, 0] + 1e-5 * H, P[v, 2], 1)
            if (
                h
                and h[0][1] < P[v, 1] - 0.0035 * H
                and P[v, 1] < h[0][1] + 0.07 * H
                and int(v) in ct
                and _raro(color(int(v)), piel)
            ):
                ocu[v] = True
        lab = sorted({w for v in np.flatnonzero(ocu) for w in vec[int(v)] if not ocu[w]})
        lab = [v for v in lab if abs(P[v, 0] - x0) < min(0.05 * H, 1.05 * ex) and fre[v]]
        cav = ocu.sum() >= 5 and len(lab) >= 4 and (P[lab][:, 0] < x0 - 0.004 * H).any() and (P[lab][:, 0] > x0 + 0.004 * H).any()
        yoj = (
            min(float(P[v_][:, 1].min()) for v_ in ojos.values())
            if len(ojos) == 2
            else (
                np.mean([frente(X_.mean(), (U1.mean() + A1.mean()) / 2) for X_, U1, A1, _m in REG.values()])
                if len(REG) == 2
                else 9e9
            )
        )
        if cav:  # los labios estan al frente de la cara; mas atras es el cuello o el casco
            vl = (float(np.median(P[lab][:, 1])) - yoj) / H
            print("LABIOS a %.3f de los ojos" % vl)
            cav = vl < 0.022 or ocu.sum() < 8 * len(lab)
        print(
            "BOCA cav",
            cav,
            "ojos a %.3f" % (ex / H),
            "lab",
            len(lab),
            "ocu",
            int(ocu.sum()),
            [round(float(k_), 3) for k_ in ((np.median(P[lab], 0) - [x0, 0, hc[2]]) / H if len(lab) else [])],
            "zo %.3f" % ((zo - hc[2]) / H),
        )
        if cav:
            import heapq

            zs = float(np.median(P[lab][:, 2]))
            mw = max(np.percentile(np.abs(P[lab][:, 0] - x0), 92), 0.01 * H)
            B = {}
            Q = []
            buenas = np.isin(Z["isla"], list(cara)) | ocu
            chicas = {
                k
                for k in set(Z["isla"][q])
                if k not in cara
                and not any(
                    (M.golpes(P[v, 0] + 1e-5 * H, P[v, 2], 1) or [(0, 9e9)])[0][1] > P[v, 1] - 0.002 * H
                    for v in np.flatnonzero(Z["isla"] == k)[:12]
                )
            }
            buenas |= np.isin(Z["isla"], list(chicas))
            zona = set(
                int(v)
                for v in np.flatnonzero(
                    buenas
                    & ca
                    & (np.abs(P[:, 0] - x0) < min(0.14 * H, 2.4 * ex))
                    & (P[:, 2] < zo + 0.02 * H)
                    & (P[:, 2] > hc[2] - 0.07 * H)
                    & ~np.isin(Z["isla"], list(io))
                )
            )
            for v in zona:
                if ocu[v]:
                    continue
                dz = P[v, 2] - zs
                if abs(P[v, 0] - x0) < mw * 0.7 and abs(dz) > 0.009 * H and abs(dz) < 0.05 * H:
                    heapq.heappush(Q, (0.0, v, 1 if dz > 0 else -1))
            centro = lambda w: abs(P[w, 0] - x0) < mw * 0.8
            for fase in (-1, 0, 1):  # -1: cada labio por su lado, sin dar la vuelta por la comisura
                while Q:
                    d_, v, s = heapq.heappop(Q)
                    if v in B:
                        continue
                    B[v] = s
                    for w in vec[v]:
                        if w in zona and w not in B and (fase == 1 or not ocu[w]) and (fase >= 0 or centro(w)):
                            heapq.heappush(Q, (d_ + float(np.linalg.norm(P[v] - P[w])), w, s))
                if fase == -1:
                    for v, s in list(B.items()):
                        for w in vec[v]:
                            if w in zona and not ocu[w] and w not in B:
                                heapq.heappush(Q, (float(np.linalg.norm(P[v] - P[w])), w, s))
                if not fase:
                    for v, s in list(B.items()):
                        for w in vec[v]:
                            if w in zona and ocu[w] and w not in B:
                                heapq.heappush(Q, (float(np.linalg.norm(P[v] - P[w])), w, s))
            for v in zona - set(B):
                B[v] = 1 if P[v, 2] > zs else -1  # dientes y piezas sueltas
            for k_ in set(Z["isla"][list(B)]):  # los dientes van enteros con un solo labio
                j = [v for v in B if Z["isla"][v] == k_]
                if k_ not in cara and len(j) < 200:
                    for v in j:
                        B[v] = 1 if np.mean(P[j][:, 2]) > zs - 0.004 * H else -1
            comi = {
                v
                for v in B
                if 0.72 * mw < abs(P[v, 0] - x0) < 1.3 * mw
                and abs(P[v, 2] - zs) < 0.006 * H
                and len({B[w] for w in vec[v] if w in B and not ocu[w]}) == 2
            }  # comisuras: casi quietas
            zb = hc[2]
            for z in np.arange(
                zs - 0.012 * H, hc[2] - 0.03 * H, -0.003 * H
            ):  # la barbilla: donde el perfil se mete hacia el cuello
                y = [h[1] for h in M.golpes(x0 + 1e-4 * H, z, 1)]
                if not y or y[0] > frente(x0, zs - 0.01 * H) + 0.022 * H:
                    zb = z
                    break
            alt = max(zs - zb, 0.015 * H)

            def boca(ab, en, su, esq=0.0):
                d = np.zeros((Z["m"], 3))
                for v, s in B.items():
                    x, y, z = P[v]
                    r = (x - x0) / mw
                    cer = math.exp(-(((z - zs) / (0.013 * H)) ** 2)) * math.exp(-((max(0, abs(r) - 1) / 0.35) ** 2))
                    d[v, 0] = (x - x0) * en * cer
                    g_ = max(0.0, 1 - min(1.0, abs(r) / 1.08) ** 2) ** 0.7
                    if s < 0:
                        baj = max(0.0, (zs - z) / alt)
                        an_ = max(0.0, 1 - min(1.0, abs(r) / (1.08 + 2.6 * min(baj, 1.4))) ** 2)
                        f = g_ * (1 - min(1, baj * 1.5)) + an_ * min(1, baj * 1.5)
                        f *= float(1 - 0.55 * liso(baj) - 0.45 * liso((baj - 1) / 0.8))
                        d[v, 2] = -ab * 0.52 * es * f
                        d[v, 1] = ab * 0.1 * es * f
                    else:
                        d[v, 2] = su * 0.55 * es * g_ * math.exp(-max(0, z - zs) / (0.012 * H))
                    if v in comi:
                        d[v, 2] *= 0.3
                    if esq:
                        d[v, 2] += (
                            esq
                            * es
                            * 0.3
                            * min(1.4, abs(r)) ** 2
                            * math.exp(-(((z - zs) / (0.013 * H)) ** 2))
                            * math.exp(-((max(0, abs(r) - 1) / 0.5) ** 2))
                        )
                return d

            for k_, (ab, en, su) in VOC.items():
                D[k_] = boca(ab, en, su)
            D["joy"] = boca(0.35, 0.18, 0.04, 0.6)
            D["sorrow"] = boca(0.05, -0.08, 0, -0.55)
            info.append(traduce("boca moviendo sus labios"))
        elif not pro.boca_nueva:
            avisar(
                traduce(
                    'La boca de este modelo es solo un dibujo: no le inventé otra. Si quieres probar, marca "Poner una boca nueva encima"'
                )
            )
        else:
            V_ = np.where(np.isfinite(YF), _hsv(CF)[2], np.nan)
            kv = max(3, int(0.016 * H / pz))
            loc = np.array(
                [
                    np.nanmedian(
                        np.where(np.isfinite(V_[max(0, i - kv) : i + kv + 1]).any(0)[None], V_[max(0, i - kv) : i + kv + 1], 1),
                        axis=0,
                    )
                    for i in range(N)
                ]
            )
            rar = rar | (
                np.isfinite(V_) & (np.nan_to_num(V_, nan=1) < 0.88 * loc)
            )  # lineas finas: mas oscuras que lo que tienen arriba y abajo
            C = [
                m
                for m in _manchas(
                    rar
                    & (M.zs[:, None] < zo - 0.008 * H)
                    & (M.zs[:, None] > hc[2] - 0.03 * H)
                    & (np.abs(M.xs - x0)[None] < 0.07 * H)
                )
                if abs(M.xs[m[:, 1]].mean() - x0) < 0.014 * H
                and (np.ptp(m[:, 1]) + 1) > 1.5 * (np.ptp(m[:, 0]) + 1) * pz / paso
                and (np.ptp(m[:, 1]) + 1) * paso > 0.012 * H
                and (np.ptp(m[:, 1]) + 1) * paso < 2.6 * ex
                and np.nanmean(YF[m[:, 0], m[:, 1]]) < yoj + 0.022 * H
            ]
            m = max(C, key=lambda m: np.ptp(m[:, 1]), default=None)
            lin = piel * 0.35
            umb = 0.14
            cj = np.abs(M.xs - x0) < 0.008 * H
            fl = [i for i in range(N) if M.zs[i] < zo and np.isfinite(YF[i, cj]).any() and np.nanmin(YF[i, cj]) < yoj + 0.02 * H]
            zb = float(M.zs[min(fl)]) if fl else hc[2]  # la barbilla
            if m is None:  # boca muy clarita: una linea suave entre la nariz y la barbilla
                for fa in (0.93, 0.96, 0.975):
                    sv = (
                        np.isfinite(V_)
                        & (np.nan_to_num(V_, nan=1) < fa * loc)
                        & (M.zs[:, None] < zo - 0.38 * (zo - zb))
                        & (M.zs[:, None] > zb + 0.12 * (zo - zb))
                        & (np.abs(M.xs - x0)[None] < 1.15 * ex)
                    )
                    C = [
                        q
                        for q in _manchas(sv)
                        if abs(M.xs[q[:, 1]].mean() - x0) < 0.25 * ex
                        and (np.ptp(q[:, 1]) + 1) * paso > 0.45 * ex
                        and (np.ptp(q[:, 1]) + 1) * paso > 2.2 * (np.ptp(q[:, 0]) + 1) * pz
                    ]
                    if C:
                        m = max(C, key=lambda q: np.ptp(q[:, 1]))
                        umb = 0.045
                        print("BOCA suave", fa)
                        break
            if m is not None:
                zs = float(M.zs[m[:, 0]].mean())
                mw = max((np.ptp(m[:, 1]) + 1) * paso / 2, 0.012 * H)
                px = CF[m[:, 0], m[:, 1], :3]
                lin = np.median(px[np.argsort(px.sum(1))[: max(3, len(px) // 3)]], axis=0)
                TX = {}  # borra la boca pintada de una copia de la textura
                for x in np.arange(x0 - mw * 1.25, x0 + mw * 1.25, paso / 3):
                    for z in np.arange(M.zs[m[:, 0].min()] - 2.5 * pz, M.zs[m[:, 0].max()] + 2.5 * pz, pz / 3):
                        t = IT[fila(z), col(x)]
                        if t < 0:
                            continue
                        co, p_ = M.texel(t, x, z)
                        if p_ is not None:
                            TX.setdefault(M.mats[M.MA[t]].name, {})[p_] = (umb > 0.1 and _raro(co, piel)) or np.abs(
                                co[:3] - piel
                            ).max() > umb
                for k_, pp_ in TX.items():
                    if not any(pp_.values()):
                        continue
                    I, im, _c = M.ims[k_]
                    J = I.copy()
                    q_ = [p for p, b in pp_.items() if b]
                    q_ = list(
                        {
                            ((x + i) % I.shape[1], (y + j) % I.shape[0])
                            for x, y in q_
                            for i in (-1, 0, 1)
                            for j in (-1, 0, 1)
                            if ((x + i) % I.shape[1], (y + j) % I.shape[0]) in pp_
                        }
                    )
                    mk = np.zeros(I.shape[:2], bool)
                    mk[[y for x, y in q_], [x for x, y in q_]] = True
                    J[mk, :3] = piel
                    for _ in range(200):
                        K = (np.roll(J, 1, 0) + np.roll(J, -1, 0) + np.roll(J, 1, 1) + np.roll(J, -1, 1)) / 4
                        J[mk, :3] = K[mk, :3]
                    ni = bpy.data.images.new(os.path.splitext(im.name)[0] + " sin boca", im.size[0], im.size[1], alpha=True)
                    ni.pixels.foreach_set(J.astype(np.float32).ravel())
                    ni.pack()
                    mt = bpy.data.materials[k_]
                    for n in mt.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image == im:
                            n.image = ni
            else:
                zs = zo - 0.6 * (zo - zb)
                mw = min(0.02 * H, 0.75 * ex)
                avisar(traduce("No vi una boca pintada: puse una donde suele ir, revísala"))
            n = 17
            t = np.linspace(-1, 1, n)
            gl_ = 0.0032 * H
            li = lambda x, z, o: (x, frente(x, z) - o * H, z)

            def curvas(ab, en, su, esq=0.0):
                X = x0 + t * mw * (1 + en)
                e = esq * es * 0.16 * np.abs(t) ** 2
                r = np.sqrt(np.maximum(0, 1 - t**2))
                f = r**1.2
                U = zs + su * 0.4 * es * f + e
                Lw = zs - ab * 0.42 * es * f * 0.95 + e
                return X, U, Lw

            def malla(*p):
                X, U, Lw = curvas(*p)
                g_ = gl_ * (0.35 + 0.65 * np.sqrt(np.maximum(0, 1 - t**2)))
                r = [[li(x, z, 0.0022) for x, z in zip(X, U + (Lw - U) * f)] for f in (0, 0.35, 0.68, 1)]
                s_ = [[li(x, z, 0.0032) for x, z in zip(X, U + g_ * k)] for k in (0.55, -0.45)]
                i_ = [[li(x, z, 0.0032) for x, z in zip(X, Lw + g_ * k)] for k in (0.3, -0.3)]
                return [np.array(r), np.array(s_), np.array(i_)]

            b0 = malla(0, 0, 0)
            K = {k_: malla(*v) for k_, v in VOC.items()}
            K["joy"] = malla(0.4, 0.15, 0, 1.2)
            K["sorrow"] = malla(0, -0.1, 0, -1.0)
            for i, (nb, mt) in enumerate(
                (
                    (
                        "Boca_dentro",
                        [
                            ("Boca", np.array([0.42, 0.11, 0.13])),
                            ("Boca", np.array([0.42, 0.11, 0.13])),
                            ("Lengua", np.array([0.86, 0.45, 0.45])),
                        ],
                    ),
                    ("Labio_arriba", [("Linea boca", lin)]),
                    ("Labio_abajo", [("Linea boca", lin)]),
                )
            ):
                nuevos.append(
                    dict(nombre=nb, base=b0[i], claves={k_: v[i] for k_, v in K.items()}, mats=mt, mitad=0.0004 * H * i)
                )
            info.append(traduce("boca nueva encima de la pintada"))
    if ver:
        return dict(
            parpados="blink" in HE or any(k_.lower().startswith("blink") for k_ in D),
            labios="a" in HE or "A" in D,
            hoja=[k_ for k_, g in (("parp", "blink"), ("boca", "a")) if g in HE],
        )
    # ------------------------------------------------ escribir shape keys y mallas nuevas
    Ri = R.T
    k = 0
    for o in L:
        n = len(o.data.vertices)
        u = Z["u"][k : k + n]
        k += n
        Wi = np.linalg.inv(np.array(o.matrix_world)[:3, :3])
        pu = []
        for nm_, d in D.items():
            x = d[u] @ Ri.T
            if np.abs(x).max() < 1e-6 * H:
                continue
            if not o.data.shape_keys:
                o.shape_key_add(name="Basis", from_mix=False)
            kb = o.shape_key_add(name=nm_, from_mix=False)
            b = np.empty(n * 3, np.float32)
            o.data.shape_keys.key_blocks[0].data.foreach_get("co", b)
            kb.data.foreach_set("co", (b.reshape(-1, 3) + x @ Wi.T).astype(np.float32).ravel())
            kb.value = 0
            pu.append(kb.name)
        if pu:
            o["cara_auto"] = pu
            o.data.update()
    if nuevos:
        V = []
        F = []
        MI = []
        ms = []
        KK = {}
        k = 0
        todas = sorted({x for z in nuevos for x in z["claves"]})
        NO = []
        for z in nuevos:
            b = z["base"]
            f, cn, _ = b.shape
            V.append(b.reshape(-1, 3))
            ref = next(iter(z["claves"].values())) if z["nombre"].startswith("Parp") else z["claves"].get("A", b)
            for i in range(f - 1):
                nm_, cl = z["mats"][i]
                ma = next((m for m in ms if m.name.split(".")[0] == "Cara " + nm_ and np.allclose(m["c"], cl)), None)
                if ma is None:
                    ma = bpy.data.materials.new("Cara " + nm_)
                    if ma.node_tree is None:
                        ma.use_nodes = True
                    lin_ = [float(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in cl]
                    p_ = next(n for n in ma.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    p_.inputs["Base Color"].default_value = [*lin_, 1]
                    p_.inputs["Roughness"].default_value = 1
                    ma.diffuse_color = [*lin_, 1]
                    ma["c"] = [float(x) for x in cl]
                    ms.append(ma)
                for j in range(cn - 1):
                    F.append([k + i * cn + j, k + (i + 1) * cn + j, k + (i + 1) * cn + j + 1, k + i * cn + j + 1])
                    MI.append(ms.index(ma))
            for nm_ in todas:
                KK.setdefault(nm_, []).append((z["claves"][nm_] if nm_ in z["claves"] else b).reshape(-1, 3))
            g1 = np.gradient(ref, axis=1)
            g0 = np.gradient(ref, axis=0)
            no = np.cross(g1, g0)
            no[..., 1] = -np.abs(no[..., 1]) - 1e-9
            no /= np.maximum(np.linalg.norm(no, axis=2, keepdims=True), 1e-12)
            NO.append((no * 0.4 + np.array([0, -1, 0.12]) * 0.6).reshape(-1, 3))
            k += f * cn
        V = np.concatenate(V) @ Ri.T
        NO = np.concatenate(NO) @ Ri.T
        NO /= np.linalg.norm(NO, axis=1, keepdims=True)
        me = bpy.data.meshes.new("Cara_nueva")
        me.from_pydata(V.tolist(), [], F)
        [me.materials.append(m) for m in ms]
        me.polygons.foreach_set("material_index", MI)
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        me.normals_split_custom_set([tuple(NO[l.vertex_index]) for l in me.loops])
        o = bpy.data.objects.new("Cara_nueva", me)
        L[0].users_collection[0].objects.link(o)
        o["cara_auto_malla"] = a.name
        o.vertex_groups.new(name=Hu["head"]).add(list(range(len(V))), 1.0, "REPLACE")
        o.shape_key_add(name="Basis", from_mix=False)
        for nm_, x in KK.items():
            kb = o.shape_key_add(name=nm_, from_mix=False)
            kb.data.foreach_set("co", (np.concatenate(x) @ Ri.T).astype(np.float32).ravel())
            kb.value = 0
        o.parent = a
        o.matrix_parent_inverse = a.matrix_world.inverted()
        o.modifiers.new("Armature", "ARMATURE").object = a
    return ", ".join(info) or traduce("nada")


def _baja_de(n, h, pad):
    k = 0
    while n and k < 200:
        if n == h:
            return True
        n = pad.get(n)
        k += 1
    return False


# =============================== FOTO Y FICHA AUTOMATICAS ===============================
FEO = re.compile(
    r"^(armature|armatura|esqueleto|rig|metarig|root|scene|escena|untitled|sin titulo|model|modelo|skeleton|mesh|object|copia|skin|body|base|character)?[\s\d]*[a-z]?$",
    re.I,
)


def limpio(t):
    t = re.sub(r"\.(blend\d*|dae|obj|fbx|glb|gltf|vrm)$", "", t, flags=re.I)
    t = re.sub(r"\.\d{3}$", "", t)
    t = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", re.sub(r"[_]+", " ", t))
    t = re.sub(r"\b(low ?poly|final|rigged|rig|model|listo|prueba|copy|copia|v?\d+(\.\d+)*)\b", " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip(" -.,")


def ficha(c, arm):
    """nombre y autor a partir del archivo, la carpeta y los textos que lo acompanan"""
    o = c.scene.get("vrm_origen") or bpy.data.filepath
    carp = os.path.dirname(o) if o else ""
    C = [arm.name if arm else "", os.path.basename(o) if o else "", re.split(r" - ", os.path.basename(carp))[-1]]
    tit = next((limpio(x) for x in C if x and not FEO.match(limpio(x)) and sum(k.isdigit() for k in x) < 0.3 * len(x)), "Modelo")
    aut = con = ""
    if carp and os.path.isdir(carp):
        for f in sorted(os.listdir(carp))[:200]:
            if re.search(r"(read.?me|leeme|licen|credit|info|terms).*\.(txt|md)$", f, re.I):
                try:
                    t = open(os.path.join(carp, f), encoding="utf-8", errors="replace").read(20000)
                except OSError:
                    continue
                q = re.search(
                    r"(?:^|\n)[^\n]{0,40}?(?:author|autor|created by|made by|model(?:ed)? by|hecho por|creado por|credits?)\s*(?:to)?\s*[:\-]?\s*([^\n]{2,60})",
                    t,
                    re.I,
                )
                w = re.search(r"https?://\S+", t)
                if q and not aut:
                    aut = q.group(1).strip(" .:*-")
                if w and not con:
                    con = w.group(0).rstrip(").,")
    return tit, aut, con


def _conf():
    return os.path.join(bpy.utils.user_resource("CONFIG", create=True), "exportar_vrm_autor.json")


def leer_conf():
    try:
        return json.load(open(_conf(), encoding="utf-8"))
    except Exception:
        return {}


def guardar_conf(**k):
    try:
        json.dump(dict(leer_conf(), **k), open(_conf(), "w", encoding="utf-8"))
    except OSError:
        pass


def mi_nombre(n=None):
    if n:
        guardar_conf(autor=n)
    return leer_conf().get("autor", "")


def sacar_foto(MD, H, P, Pa, orden, mats, S, ruta):
    """retrato con la misma sombra toon del VRM: brazos abajo, ligeramente de lado"""
    from mathutils import Vector

    sc = bpy.data.scenes.new("Foto")
    D = {n: np.eye(4) for n in orden}
    for l, s in (("left", 1), ("right", -1)):
        D[H[l + "UpperArm"]] = l
    for n in orden:
        p = D[Pa[n]] if Pa[n] else np.eye(4)
        if isinstance(D[n], str):
            a = math.radians(68) * (1 if D[n] == "left" else -1)
            X = np.eye(4)
            X[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
            X[:3, 3] = P[n] - X[:3, :3] @ P[n]
            D[n] = p @ X
        else:
            D[n] = p.copy()
    Da = np.array([D[n] for n in orden])
    hechos = {}
    tonos = []
    cab = []
    ic = orden.index(H["head"])

    def mat(m):
        k = m.name if m else ""
        if k in hechos:
            return hechos[k]
        r = mirar_material(m, False) if m else {"img": None, "color": [0.8] * 3, "modo": "OPAQUE"}
        q = bpy.data.materials.new("foto")
        if q.node_tree is None:
            q.use_nodes = True
        nt = q.node_tree
        nt.nodes.clear()
        N = nt.nodes.new
        K = nt.links.new
        ou = N("ShaderNodeOutputMaterial")
        em = N("ShaderNodeEmission")
        mx = N("ShaderNodeMixRGB")
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1
        lin = lambda c: [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        if r["img"]:
            t = N("ShaderNodeTexImage")
            t.image = r["img"]
            t.interpolation = "Closest" if r.get("cerca") else "Linear"
            K(t.outputs[0], mx.inputs[1])
        else:
            mx.inputs[1].default_value = [*lin(r["color"]), 1]
        g = N("ShaderNodeNewGeometry")
        d = N("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        d.inputs[1].default_value = (-0.35, -0.8, 0.5)
        K(g.outputs["Normal"], d.inputs[0])
        c = N("ShaderNodeMath")
        c.operation = "GREATER_THAN"
        c.inputs[1].default_value = 0
        K(d.outputs["Value"], c.inputs[0])
        m2 = N("ShaderNodeMixRGB")
        m2.inputs[1].default_value = [*(lin(S["sombra"]) if S["estilo"] == "TOON" else [1, 1, 1]), 1]
        m2.inputs[2].default_value = (1, 1, 1, 1)
        K(c.outputs[0], m2.inputs[0])
        K(m2.outputs[0], mx.inputs[2])
        K(mx.outputs[0], em.inputs[0])
        if r["img"] and r["modo"] != "OPAQUE":
            tr = N("ShaderNodeBsdfTransparent")
            ms = N("ShaderNodeMixShader")
            K(t.outputs[1], ms.inputs[0])
            K(tr.outputs[0], ms.inputs[1])
            K(em.outputs[0], ms.inputs[2])
            K(ms.outputs[0], ou.inputs[0])
        else:
            K(em.outputs[0], ou.inputs[0])
        hechos[k] = q
        return q

    for d in MD:
        A = np.einsum("vk,vkij->vij", d["We"], Da[d["J"]])
        v = np.einsum("vij,vj->vi", A[:, :3, :3], d["co"]) + A[:, :3, 3]
        cab.append(v[(d["J"][np.arange(len(v)), d["We"].argmax(1)] == ic)])
        me = bpy.data.meshes.new("f")
        me.from_pydata(v.tolist(), [], d["lv"][d["tl"]].tolist())
        for m in d["mats"]:
            me.materials.append(mat(m))
        me.polygons.foreach_set("material_index", np.minimum(d["tm"], len(d["mats"]) - 1))
        me.polygons.foreach_set("use_smooth", [True] * len(d["tl"]))
        u = me.uv_layers.new(name="u")
        q = np.zeros((len(d["tl"]) * 3, 2), np.float32)
        for s_ in np.unique(d["tm"]):
            m = d["mats"][min(s_, len(d["mats"]) - 1)]
            un, ba = mats.get(m.name if m else "Sin material", (None, (1, 1, 0, 0)))
            w = d["uv"].get(un or d["act"])
            j = np.flatnonzero(d["tm"] == s_)
            if w is not None:
                q[(j[:, None] * 3 + [0, 1, 2]).ravel()] = w[d["tl"][j].ravel()] * np.array(ba[:2], np.float32) + np.array(
                    ba[2:], np.float32
                )
        u.uv.foreach_set("vector", q.ravel())
        nn = d["ln"][d["tl"].ravel()]
        me.normals_split_custom_set(nn.tolist()) if len(me.loops) == len(nn) else None
        sc.collection.objects.link(bpy.data.objects.new("f", me))
    cab = np.concatenate([x for x in cab if len(x)] or [np.array([P[H["head"]]])])
    a = P[H["head"]]
    al = max(cab[:, 2].max() - a[2], 1e-3)
    an = max(np.percentile(np.abs(cab[:, 0] - a[0]), 98) * 2, al)
    lado = max(al * 1.75, an * 1.3)
    ce = Vector((a[0], a[1], a[2] + al - lado * 0.44))
    di = Vector((-0.28, -1, 0.06)).normalized()
    ca = bpy.data.cameras.new("c")
    ca.type = "PERSP"
    ca.lens = 85
    ca.clip_end = 1e4
    ca.clip_start = lado * 0.01
    o = bpy.data.objects.new("c", ca)
    sc.collection.objects.link(o)
    sc.camera = o
    o.location = ce + di * lado * 85 / 36
    o.rotation_euler = (-di).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("f")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    b = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if b:
        b.inputs[0].default_value = (0.60, 0.52, 0.86, 1)
        b.inputs[1].default_value = 1
    R = sc.render
    R.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 16
    R.resolution_x = R.resolution_y = 512
    R.resolution_percentage = 100
    R.film_transparent = False
    R.image_settings.file_format = "JPEG"
    R.image_settings.quality = 90
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    R.filepath = ruta
    bpy.ops.render.render(write_still=True, scene=sc.name)
    return open(ruta, "rb").read()


# =============================== PANEL DE BLENDER ===============================
def es_arm(self, o):
    return o.type == "ARMATURE"


def busca_hueso(self, c, t):
    a = c.scene.vrm_uni.arm
    return ["-"] + [b.name for b in a.data.bones if t.lower() in b.name.lower()] if a else []


def busca_clave(self, c, t):
    a = c.scene.vrm_uni.arm
    ini, _, u = t.rpartition(" + ")
    ini = ini + " + " if ini else ""
    return ["-"] + [ini + k for k in claves(mallas_de(a)) + list(caritas(mallas_de(a))) if u.lower() in k.lower()] if a else []


class VU_hueso(bpy.types.PropertyGroup):
    hueso: StringProperty(
        name="Hueso", search=busca_hueso, search_options={"SUGGESTION"}, description="Escribe - para no usar ninguno"
    )


class VU_expr(bpy.types.PropertyGroup):
    clave: StringProperty(
        name="Shape key",
        search=busca_clave,
        search_options={"SUGGESTION"},
        description="Puedes sumar varias:  sonrisa + ojos_felices.  Escribe - para no usar ninguna",
    )


ZONAS = dict(
    hombro="Hombros", codo="Codos y manos", cadera="Cadera", rodilla="Rodillas y pies", cuello="Cuello y cabeza", torso="Torso"
)
FALLO = dict(estira="se estira", abre="se abre una costura", sigue="se mueve y no debería")


class VU_zona(bpy.types.PropertyGroup):
    nivel: bpy.props.IntProperty()
    texto: StringProperty()
    pose: StringProperty()
    malla: StringProperty()
    puntos: StringProperty()


class VU_ajustes(bpy.types.PropertyGroup):
    arm: PointerProperty(name="Armature", type=bpy.types.Object, poll=es_arm)
    huesos: CollectionProperty(type=VU_hueso)
    expr: CollectionProperty(type=VU_expr)
    ver_huesos: BoolProperty(name="Huesos")
    ver_dedos: BoolProperty(name="Mostrar dedos")
    ver_expr: BoolProperty(name="Expresiones")
    ver_fis: BoolProperty(name="Físicas")
    ver_aspecto: BoolProperty(name="Aspecto y tamaño")
    ver_ficha: BoolProperty(name="Ficha del modelo")
    tpose: BoolProperty(name="Poner en T", default=True, description="VRM necesita al personaje en T. Tu archivo no cambia")
    piernas: BoolProperty(
        name="Enderezar huesos de piernas",
        default=True,
        description="Evita que las piernas se junten en VSeeFace. La forma del modelo no cambia",
    )
    brazos: FloatProperty(
        name="Subir brazos (grados)",
        default=0,
        min=0,
        max=20,
        description="Aleja los brazos del cuerpo. Útil con ropa ancha (prueba 5 a 8)",
    )
    altura: FloatProperty(name="Altura final (m)", default=0, min=0, max=10, description="0 = dejarla como está")
    respetar: BoolProperty(
        name="Usar valores actuales de shape keys",
        default=False,
        description="Actívalo si usas shape keys para dar forma al cuerpo",
    )
    formato: EnumProperty(
        name="Formato",
        description="VSeeFace solo abre VRM 0.x. Warudo y VNyan abren los dos",
        items=[
            ("0", "VRM 0.x", "Para VSeeFace y casi todos los programas"),
            ("1", "VRM 1.0", "Para Warudo, VNyan y otros programas nuevos. VSeeFace no lo abre"),
            ("AMBOS", "Los dos", "Guarda dos archivos: nombre.vrm y nombre_vrm1.vrm"),
        ],
    )
    estilo: EnumProperty(name="Estilo", items=[("TOON", "Toon", "Sombra dura"), ("PLANO", "Plano", "Sin sombra")])
    sombra: FloatVectorProperty(name="Sombra", subtype="COLOR_GAMMA", default=(0.82, 0.74, 0.86), min=0, max=1)
    contorno: FloatProperty(name="Contorno (mm)", default=0, min=0, max=10)
    color_contorno: FloatVectorProperty(name="Color contorno", subtype="COLOR_GAMMA", default=(0.16, 0.09, 0.13), min=0, max=1)
    sat: FloatProperty(name="Saturación", default=1, min=0, max=2)
    con: FloatProperty(name="Contraste", default=1, min=0.5, max=2)
    tope: EnumProperty(name="Textura máxima", items=[(x, x, "") for x in ("1024", "2048", "4096", "8192")], default="4096")
    ver_extra: BoolProperty(name="Opcionales", default=True)
    extra_parp: BoolProperty(
        name="Parpadeo",
        default=False,
        description="Crea el parpadeo moviendo los párpados que el modelo ya trae, o con los ojos cerrados de su hoja de dibujos",
    )
    extra_boca: BoolProperty(
        name="Boca",
        default=False,
        description="Crea vocales, alegría y tristeza moviendo los labios que el modelo ya trae, o con las bocas de su hoja de dibujos",
    )
    extra_pelo: BoolProperty(
        name="Física en el pelo",
        default=False,
        description="Si el pelo está pegado a la cabeza, le crea huesos para que se mueva",
    )
    parp_nuevo: BoolProperty(
        name="Poner párpados nuevos encima",
        default=False,
        description="Para ojos pintados o sin párpado propio: pone unos nuevos encima. Puede no calzar con todos los modelos, revísalo",
    )
    boca_nueva: BoolProperty(
        name="Poner una boca nueva encima",
        default=False,
        description="Para bocas pintadas: borra la línea y pone una nueva encima. Puede no calzar con todos los modelos, revísala",
    )
    colgantes: BoolProperty(
        name="Con física en pelo, falda y listones",
        default=True,
        description="Al crear el esqueleto, pone cadenas de huesos a las coletas largas, corbatas y faldas que sean piezas sueltas",
    )
    fis_auto: BoolProperty(
        name="Detectar por nombre", default=True, description="pelo, falda, cola, cadena... (también en inglés)"
    )
    choques: BoolProperty(name="Colisiones con el cuerpo", default=True)
    foto_auto: BoolProperty(
        name="Sacar foto automática", default=True, description="Si no eliges una miniatura, le toma un retrato al exportar"
    )
    mio: BoolProperty(
        name="Lo hice yo",
        default=False,
        description="Pone tu nombre como autor. Se recuerda para la próxima",
        update=lambda s, c: setattr(s, "autor", mi_nombre()) if s.mio and mi_nombre() else None,
    )
    version: StringProperty(name="Versión")
    auto_t: StringProperty()
    titulo: StringProperty(name="Nombre")
    autor: StringProperty(name="Autor")
    contacto: StringProperty(name="Contacto")
    foto: StringProperty(name="Miniatura", subtype="FILE_PATH")
    quien: EnumProperty(
        name="Quién lo usa",
        items=[("OnlyAuthor", "Solo yo", ""), ("ExplicitlyLicensedPerson", "Quien yo autorice", ""), ("Everyone", "Todos", "")],
    )
    comercial: EnumProperty(name="Uso comercial", items=[("Disallow", "No", ""), ("Allow", "Sí", "")])
    informe: StringProperty()
    zonas: CollectionProperty(type=VU_zona)
    arreglable: BoolProperty()
    ultimo: StringProperty()
    ultimo1: StringProperty()
    origen: StringProperty()
    trae: StringProperty()
    vf_fis: BoolProperty()
    usar_vf: BoolProperty(
        name="Exportar con los datos de VRM format",
        description="La ficha, los huesos y la física salen como estén en los paneles de VRM format, no como están aquí",
    )


# ------------- datos en los paneles de VRM format (opcional) -------------
PERMISO = dict(OnlyAuthor="onlyAuthor", ExplicitlyLicensedPerson="onlySeparatelyLicensedPerson", Everyone="everyone")
VARIOS_VF = dict(  # casillas de VRM 1.0: panel de VRM format -> nombre en el archivo
    allow_excessively_violent_usage="allowExcessivelyViolentUsage",
    allow_excessively_sexual_usage="allowExcessivelySexualUsage",
    allow_political_or_religious_usage="allowPoliticalOrReligiousUsage",
    allow_antisocial_or_hate_usage="allowAntisocialOrHateUsage",
    allow_redistribution="allowRedistribution",
)


def hay_vrm_format():
    """la extension VRM format (extensions.blender.org/add-ons/vrm) esta instalada y activa. No hace falta para exportar"""
    return hasattr(bpy.types, "IMPORT_SCENE_OT_vrm")


def hueso_vf(h):
    """nombre del hueso en VRM 1.0 como lo escribe VRM format: leftThumbProximal -> left_thumb_metacarpal"""
    h = h.replace("ThumbProximal", "ThumbMetacarpal").replace("ThumbIntermediate", "ThumbProximal")
    return re.sub(r"([A-Z])", r"_\1", h).lower()


def llenar_vrm_format(s, H, primera):
    """escribe ficha y huesos en los paneles de VRM format. Despues de la primera vez solo completa lo que este vacio"""
    e = s.arm.data.vrm_addon_extension
    m0, m1 = e.vrm0.meta, e.vrm1.meta
    if primera:
        e.spec_version = "0.0" if s.formato == "0" else "1.0"
        m0.allowed_user_name, m1.avatar_permission = s.quien, PERMISO[s.quien]
        m0.commercial_ussage_name = s.comercial
        m1.commercial_usage = "personalProfit" if s.comercial == "Allow" else "personalNonProfit"
    foto = None
    if s.foto and os.path.isfile(bpy.path.abspath(s.foto)):
        foto = bpy.data.images.load(bpy.path.abspath(s.foto), check_existing=True)
    ver = s.version or time.strftime("%Y.%m.%d")
    for m, x in ((m0, dict(title=s.titulo or s.arm.name, author=s.autor)), (m1, dict(vrm_name=s.titulo or s.arm.name))):
        for k, v in dict(x, version=ver, contact_information=s.contacto).items():
            if v and not getattr(m, k):
                setattr(m, k, v)
    if s.autor and not any(a.value for a in m1.authors):
        (m1.authors[0] if len(m1.authors) else m1.authors.add()).value = s.autor
    if foto and not m0.texture:
        m0.texture = foto
    if foto and not m1.thumbnail_image:
        m1.thumbnail_image = foto
    B0 = e.vrm0.humanoid.human_bones
    D0 = {b.bone: b for b in B0}
    for h, n in H.items():
        if h not in D0:
            D0[h] = B0.add()
            D0[h].bone = h
        for b in (D0[h], getattr(e.vrm1.humanoid.human_bones, hueso_vf(h), None)):
            if b and (primera or not b.node.bone_name):
                b.node.bone_name = n
    if primera:  # lo que VRM format adivino y el modelo no usa
        for h in TODOS:
            for b in (D0.get(h), getattr(e.vrm1.humanoid.human_bones, hueso_vf(h), None)):
                if b and h not in H and b.node.bone_name:
                    b.node.bone_name = ""


def llenar_fisica_vf(c, s):
    """pone en los paneles de VRM format los resortes y bolitas que calcula Model2VRM.   Lo que ya habia no se toca"""
    import uuid
    from mathutils import Matrix, Vector

    arm = s.arm
    e = arm.data.vrm_addon_extension
    uno = e.spec_version != "0.0"
    vistos = set(arm.get("vrm_vf_raices") or [])
    if uno:
        sb = e.spring_bone1
        hay = {j.node.bone_name for q in sb.springs for j in q.joints}
        vacio = not len(sb.springs)
    else:
        sa = e.vrm0.secondary_animation
        hay = {b.bone_name for q in sa.bone_groups for b in q.bones}
        vacio = not len(sa.bone_groups)
    a_ = s.vf_fis
    s.vf_fis = False  # la cuenta sale del modelo, no de lo que ya este en los paneles
    try:
        F = lanzar(c, "", "0", "fisica")
    finally:
        s.vf_fis = a_
    nue = [g for g in F["grupos"] if g["bones"][0] not in hay and (vacio or g["bones"][0] not in vistos)]
    if not nue:
        s.vf_fis = s.vf_fis or bool(hay)
        return 0
    # las bolitas que puso Model2VRM se rehacen, porque dependen de que cadenas hay; las de la persona se quedan
    mias = [o for o in c.scene.objects if o.get("model2vrm_choque") == arm.name]
    if uno:
        for i in reversed(range(len(sb.colliders))):
            if sb.colliders[i].bpy_object in mias:
                sb.colliders.remove(i)
        for i in reversed(range(len(sb.collider_groups))):
            if sb.collider_groups[i].vrm_name.startswith("Model2VRM"):
                sb.collider_groups.remove(i)
    else:
        for i in reversed(range(len(sa.collider_groups))):
            q = sa.collider_groups[i].colliders
            if len(q) and all(k.bpy_object in mias for k in q):
                sa.collider_groups.remove(i)
    for o in mias:
        bpy.data.objects.remove(o, do_unlink=True)
    col = bpy.data.collections.get("Model2VRM choques") or bpy.data.collections.new("Model2VRM choques")
    if col.name not in c.scene.collection.children:
        c.scene.collection.children.link(col)
    por = {}
    for k in F["choques"]:
        por.setdefault(k["hueso"], []).append(k)
    ids = []
    esc = sum(abs(x) for x in arm.matrix_world.to_scale()) / 3
    for n, ks in por.items():
        OB = []
        for k in ks:
            o = bpy.data.objects.new("%s choque" % n, None)
            col.objects.link(o)
            o["model2vrm_choque"] = arm.name
            o.empty_display_type = "SPHERE"
            o.parent, o.parent_type, o.parent_bone = arm, "BONE", n
            OB.append((o, k))
        c.view_layer.update()
        for o, k in OB:
            o.matrix_world = Matrix.Translation(Vector(k["pos"]))
            o.empty_display_size = k["r"]
        ids.append(uuid.uuid4().hex)
        if uno:
            g = sb.collider_groups.add()
            g.uuid = ids[-1]
            g.vrm_name = "Model2VRM " + n
            for o, k in OB:
                q = sb.colliders.add()
                q.uuid = uuid.uuid4().hex
                q.bpy_object = o
                q.node.bone_name = n
                o.matrix_world = Matrix.Translation(Vector(k["pos"]))
                g.colliders.add().collider_uuid = q.uuid
        else:
            g = sa.collider_groups.add()
            g.uuid = ids[-1]
            for o, _k in OB:
                g.colliders.add().bpy_object = o
            g.node.bone_name = n
    viejas = [q for q in (sb.springs if uno else sa.bone_groups)]
    for q in viejas:  # sus grupos de choque se rehicieron: se vuelven a conectar
        for i in reversed(range(len(q.collider_groups))):
            if not q.collider_groups[i].collider_group_uuid:
                q.collider_groups.remove(i)
        for i in ids:
            q.collider_groups.add().collider_group_uuid = i
    for g in nue:
        if uno:
            cad, b = [], arm.data.bones[g["bones"][0]]
            while b:
                cad.append(b.name)
                b = max(b.children, key=lambda x: len(x.children_recursive), default=None)
            q = sb.springs.add()
            q.vrm_name = g["nombre"]
            for n in cad:
                j = q.joints.add()
                j.node.bone_name = n
                j.stiffness, j.gravity_power, j.drag_force, j.hit_radius = g["st"], g["gr"], g["dr"], g["r"]
        else:
            q = sa.bone_groups.add()
            q.comment = g["nombre"]
            q.stiffiness, q.gravity_power, q.drag_force, q.hit_radius = g["st"], g["gr"], g["dr"], g["r"]
            q.gravity_dir = (0, 0, -1)
            q.bones.add().bone_name = g["bones"][0]
        for i in ids:
            q.collider_groups.add().collider_group_uuid = i
    arm["vrm_vf_raices"] = sorted(vistos | {n for g in F["grupos"] for n in g["bones"]})
    s.vf_fis = True
    return len(nue)


def leer_fisica_vf(arm):
    """los resortes y bolitas como esten ahora en los paneles de VRM format"""
    from mathutils import Matrix

    e = arm.data.vrm_addon_extension
    G, C = [], []
    AW = arm.matrix_world

    def bola(o, n):
        if not o or n not in arm.data.bones:
            return
        # donde quedaria con el modelo en reposo
        M = AW @ arm.data.bones[n].matrix_local @ (AW @ arm.pose.bones[n].matrix).inverted() @ o.matrix_world
        z = sum(abs(x) for x in o.matrix_world.to_scale()) / 3
        C.append(dict(hueso=n, pos=list(M.translation), r=o.empty_display_size * z))

    def grupo(nom, bones, st, gr, dr, r):
        b = [n for n in bones if n in arm.data.bones]
        if b:
            t = nom.split(":")[0].strip()
            G.append(dict(nombre=nom, tipo=t if t in TIPOS else "PELO", bones=b, st=st, gr=gr, dr=dr, r=r))

    if e.spec_version != "0.0":
        sb = e.spring_bone1
        for q in sb.springs:
            if len(q.joints):
                j = q.joints[0]
                grupo(q.vrm_name, [j.node.bone_name], j.stiffness, j.gravity_power, j.drag_force, j.hit_radius)
        for q in sb.colliders:
            bola(q.bpy_object, q.node.bone_name)
            if q.shape_type == "Capsule" and q.bpy_object and q.bpy_object.children:  # capsula: tres bolitas a lo largo
                f = q.bpy_object.children[0]
                k0 = dict(C[-1])
                bola(f, q.node.bone_name)
                C[-1]["r"] = k0["r"]
                C.append(dict(k0, pos=[(x + y) / 2 for x, y in zip(k0["pos"], C[-1]["pos"])]))
    else:
        sa = e.vrm0.secondary_animation
        for q in sa.bone_groups:
            grupo(q.comment, [b.bone_name for b in q.bones], q.stiffiness, q.gravity_power, q.drag_force, q.hit_radius)
        for g in sa.collider_groups:
            for q in g.colliders:
                bola(q.bpy_object, g.node.bone_name)
    return dict(grupos=G, choques=C, vistos=list(arm.get("vrm_vf_raices") or []))


def leer_vrm_format(arm):
    """lo que diga ahora el panel de VRM format, para exportar con eso -> ficha y huesos"""
    e = getattr(arm.data, "vrm_addon_extension", None) if arm else None
    if not e or not hay_vrm_format():
        return None
    uno = e.spec_version != "0.0"
    if uno:
        m = e.vrm1.meta
        aut = [a.value for a in m.authors if a.value]
        ref = [a.value for a in m.references if a.value]
        m1 = dict(
            name=m.vrm_name,
            version=m.version,
            authors=aut,
            copyrightInformation=m.copyright_information,
            contactInformation=m.contact_information,
            references=ref,
            thirdPartyLicenses=m.third_party_licenses,
            avatarPermission=m.avatar_permission,
            commercialUsage=m.commercial_usage,
            creditNotation=m.credit_notation,
            modification=m.modification,
            otherLicenseUrl=m.other_license_url,
            **{v: bool(getattr(m, k)) for k, v in VARIOS_VF.items()},
        )
        si = lambda x: "Allow" if x else "Disallow"
        m0 = dict(
            title=m.vrm_name,
            version=m.version,
            author=", ".join(aut),
            contactInformation=m.contact_information,
            reference=", ".join(ref),
            allowedUserName={v: k for k, v in PERMISO.items()}[m.avatar_permission],
            violentUssageName=si(m.allow_excessively_violent_usage),
            sexualUssageName=si(m.allow_excessively_sexual_usage),
            commercialUssageName=si(m.commercial_usage != "personalNonProfit"),
            licenseName="Other" if m.other_license_url else "Redistribution_Prohibited",
            otherLicenseUrl=m.other_license_url,
        )
        foto = m.thumbnail_image
        hu = {h: getattr(e.vrm1.humanoid.human_bones, hueso_vf(h), None) for h in TODOS}
    else:
        m = e.vrm0.meta
        m0 = dict(
            title=m.title,
            version=m.version,
            author=m.author,
            contactInformation=m.contact_information,
            reference=m.reference,
            allowedUserName=m.allowed_user_name,
            violentUssageName=m.violent_ussage_name,
            sexualUssageName=m.sexual_ussage_name,
            commercialUssageName=m.commercial_ussage_name,
            otherPermissionUrl=m.other_permission_url,
            licenseName=m.license_name,
            otherLicenseUrl=m.other_license_url,
        )
        libre = m.license_name.startswith("CC")
        m1 = dict(
            name=m.title,
            version=m.version,
            authors=[m.author] if m.author else [],
            contactInformation=m.contact_information,
            references=[m.reference] if m.reference else [],
            avatarPermission=PERMISO[m.allowed_user_name],
            commercialUsage="personalProfit" if m.commercial_ussage_name == "Allow" else "personalNonProfit",
            allowExcessivelyViolentUsage=m.violent_ussage_name == "Allow",
            allowExcessivelySexualUsage=m.sexual_ussage_name == "Allow",
            allowRedistribution=libre,
            modification="allowModificationRedistribution" if libre and "ND" not in m.license_name else "prohibited",
            otherLicenseUrl=m.other_license_url or m.other_permission_url,
        )
        foto = m.texture
        q = {b.bone: b for b in e.vrm0.humanoid.human_bones}
        hu = {h: q.get(h) for h in TODOS}
    return dict(
        ficha=dict(m0=m0, m1=m1, foto=foto.name if foto else ""),
        huesos={h: b.node.bone_name for h, b in hu.items() if b and b.node.bone_name in arm.data.bones},
    )


def ajustes(s):
    vf = leer_vrm_format(s.arm) if s.usar_vf else None
    if vf and s.vf_fis:
        vf["ficha"]["fis"] = leer_fisica_vf(s.arm)
    return dict(
        vf=vf and vf["ficha"],
        huesos=dict({h.name: h.hueso for h in s.huesos if h.hueso}, **(vf["huesos"] if vf else {})),
        expr={e.name: e.clave for e in s.expr if e.clave},
        tpose=s.tpose,
        piernas=s.piernas,
        brazos=s.brazos,
        altura=s.altura,
        respetar=s.respetar,
        estilo=s.estilo,
        sombra=list(s.sombra),
        contorno=s.contorno,
        color_contorno=list(s.color_contorno),
        sat=s.sat,
        con=s.con,
        tope=s.tope,
        fis_auto=s.fis_auto,
        choques=s.choques,
        titulo=s.titulo,
        autor=s.autor,
        contacto=s.contacto,
        foto_auto=s.foto_auto,
        version=s.version or time.strftime("%Y.%m.%d"),
        origen=(lambda o: os.path.basename(os.path.dirname(o)) or os.path.basename(o) if o else "")(
            bpy.context.scene.get("vrm_origen") or bpy.data.filepath
        ),
        quien=s.quien,
        comercial=s.comercial,
        foto=bpy.path.abspath(s.foto) if s.foto else "",
    )


def elegir(c):
    a = [o for o in c.scene.objects if o.type == "ARMATURE"]
    if not a:
        raise Aviso(traduce("No hay ningún Armature en la escena"))
    o = c.object
    if o and o.type == "ARMATURE" and mallas_de(o):
        return o
    if o and o.find_armature():
        return o.find_armature()
    return max(a, key=lambda x: sum(len(m.data.vertices) if m.type == "MESH" else 1 for m, _ in mallas_de(x)))


def analizar(s, manual):
    AVISOS.clear()
    a = s.arm
    L = mallas_de(a)
    if not L:
        raise Aviso(traduce('No hay mallas unidas a "%s". Únelas con Ctrl+P > With Automatic Weights') % a.name)
    H, cand, pad, _ = esqueleto(a, L, manual, [b.name for b in a.data.bones if b.get("vrm_fisica") in TIPOS])
    return L, H, cand, pad


def ver_que_trae(c, s, L, H, pad, cand, todo=False):
    """parpadeo, boca y pelo con fisica: si ya estan, o si el modelo tiene con que hacerlos"""
    K = {e.name: e.clave for e in s.expr if e.clave}
    M = [o for o, k in L if o.type == "MESH" and k == "pesos"]
    mio = {k for o in M for k in list(o.get("cara_auto") or [])}
    for o in c.scene.objects:
        if o.get("cara_auto_malla") == s.arm.name and o.data.shape_keys:
            mio |= {k.name for k in o.data.shape_keys.key_blocks[1:]}
    R = {}
    for q, ks in (("parp", ("blink", "blink_l", "blink_r")), ("boca", ("a", "i", "u", "e", "o"))):
        x = list(dict.fromkeys(y for k in ks if k in K for y in K[k].split(" + ")))
        if x:
            R[q] = ["puesto" if set(x) <= mio else "si", ", ".join(x[:5])]
    n = sum(len(o.data.vertices) for o in M)
    firma = [s.arm.name, n, len(M)]  # mirar la cara tarda: si es el mismo modelo, sirve lo de antes
    try:
        antes = json.loads(s.trae)
    except ValueError:
        antes = {}
    if antes.get("firma") == firma and "nose" not in (antes["cara"] or ["nose"]):
        cara = antes["cara"]
    else:
        cara = None
    if len(R) < 2 and cara:
        for q, x in zip(("parp", "boca"), cara):
            R.setdefault(q, [x, ""])
    elif len(R) < 2:
        g = {}
        pp = s.arm.data.pose_position
        ap = s.parp_nuevo, s.boca_nueva
        av = list(AVISOS)
        try:
            s.arm.data.pose_position = "REST"
            c.view_layer.update()
            s.parp_nuevo = s.boca_nueva = False
            g = _crear_cara(c, s.arm, M, ver=True) if M and (todo or n < 25000) else {}
        except Exception as e:  # solo es informacion: si no se puede mirar, no se dice nada
            print("VER CARA", e)
        finally:
            s.parp_nuevo, s.boca_nueva = ap
            s.arm.data.pose_position = pp
            AVISOS[:] = av
        for q, k in (("parp", "parpados"), ("boca", "labios")):
            if q not in R:
                R[q] = ["hoja" if q in g.get("hoja", []) else "mueve" if g[k] else "dibujo", ""] if k in g else ["nose", ""]
        cara = [
            "hoja" if q in g.get("hoja", []) else "mueve" if g.get(k) else "dibujo" if k in g else "nose"
            for q, k in (("parp", "parpados"), ("boca", "labios"))
        ]
    F, _ = fisicas(s.arm, cand, pad, H, s.fis_auto)
    R["pelo"] = ["si", str(len(F["PELO"]))] if F.get("PELO") else ["no", ""]
    s.trae = json.dumps(dict(R, firma=firma, cara=cara))
    if R["parp"][0] == "si":
        s.extra_parp = False
    if R["boca"][0] == "si":
        s.extra_boca = False
    if R["pelo"][0] == "si":
        s.extra_pelo = False


TRAE = {
    "parp": {
        "si": ("Parpadeo: ya tiene (%s)", "CHECKMARK"),
        "puesto": ("Parpadeo: agregado (%s)", "CHECKMARK"),
        "mueve": ("Parpadeo: no, pero tiene párpados para moverlos", "ADD"),
        "hoja": ("Parpadeo: no, pero su hoja trae ojos cerrados", "ADD"),
        "dibujo": ("Parpadeo: no, y no trae párpados", "X"),
        "nose": ("Parpadeo: no. Pulsa Revisar para ver si tiene párpados", "QUESTION"),
    },
    "boca": {
        "si": ("Boca: ya tiene (%s)", "CHECKMARK"),
        "puesto": ("Boca: agregada (%s)", "CHECKMARK"),
        "mueve": ("Boca: no, pero tiene labios para moverlos", "ADD"),
        "hoja": ("Boca: no, pero su hoja trae bocas dibujadas", "ADD"),
        "dibujo": ("Boca: es un dibujo, no se mueve", "X"),
        "nose": ("Boca: no. Pulsa Revisar para ver si tiene labios", "QUESTION"),
    },
    "pelo": {"si": ("Física en el pelo: ya tiene (%s cadenas)", "CHECKMARK"), "no": ("Física en el pelo: no", "X")},
}


class VU_OT_detectar(bpy.types.Operator):
    bl_idname = "vrm_uni.detectar"
    bl_label = "Detectar"
    bl_description = "Busca el Armature, los huesos y las expresiones"
    bl_options = {"UNDO"}

    def execute(self, c):
        s = c.scene.vrm_uni
        try:
            if (
                not s.arm
                or s.arm.name not in c.scene.objects
                or (c.object and c.object.type == "ARMATURE" and mallas_de(c.object))
            ):
                s.arm = elegir(c)
            L, H, cand, pad = analizar(s, {})
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        s.huesos.clear()
        s.zonas.clear()
        s.expr.clear()
        for h in TODOS:
            x = s.huesos.add()
            x.name = h
            x.hueso = H.get(h, "")
        E = {p: k for _, p, k in expresiones(claves(L) + list(caritas(L)), {}) if p not in ("neutral", "unknown")}
        try:
            hc_ = json.loads(s.arm["vrm_cara"]) if "vrm_cara" in s.arm else {}
        except Exception:
            hc_ = {}
        hay_ = set(caritas(L))
        hc_ = {k: [x for x in v if x in hay_] for k, v in hc_.items()}
        for p, _, _ in PRE:
            x = s.expr.add()
            x.name = p
            x.clave = " + ".join(E.get(p) or hc_.get(p) or [])
        ver_que_trae(c, s, L, H, pad, cand)
        f = faltan(H)
        s.ver_huesos = bool(f)
        s.informe = ""
        t, au, co = ficha(c, s.arm)
        if not s.titulo or s.titulo == s.auto_t:
            s.titulo = s.auto_t = t
        if not s.autor and au:
            s.autor = au
        if not s.contacto and co:
            s.contacto = co
        s.version = time.strftime("%Y.%m.%d")
        self.report(
            {"WARNING"} if f else {"INFO"},
            (
                (traduce("Faltan: ") + ", ".join(map(bonito, f)))
                if f
                else traduce("%s: %d mallas, %d huesos reconocidos") % (s.arm.name, len(L), len(H))
            ),
        )
        return {"FINISHED"}


def llenar_zonas(s, R):
    s.zonas.clear()
    for z in ZONAS:
        q = sorted((r for r in R if r["zona"] == z), key=lambda r: -r["x"])
        x = s.zonas.add()
        x.name = z
        if q:
            q = q[0]
            x.nivel = 2 if q["x"] >= 2.4 else 1
            x.texto = "%s %s" % (traduce(FALLO[q["tipo"]]), traduce(poses_prueba()[q["pose"]][0]))
            x.pose, x.malla, x.puntos = q["pose"], q["malla"], json.dumps(q["puntos"])


# =============================== ARREGLAR ===============================
def perdidos(L, arm, H):
    """puntos atados a un hueso suelto que no es del cuerpo y esta lejos de ellos: se quedan quietos -> {malla: [puntos]}"""
    hum = set(H.values())
    su = {}
    for b in arm.data.bones:
        if b.name not in hum and not any(p.name in hum for p in b.parent_recursive) and b.get("vrm_fisica") not in TIPOS:
            su[b.name] = (np.array(arm.matrix_world @ b.head_local), np.array(arm.matrix_world @ b.tail_local))
    if not su:
        return {}
    pie = [arm.matrix_world @ arm.data.bones[n].head_local for n in hum]
    al = max(p.z for p in pie) - min(p.z for p in pie)
    R = {}
    for o, k in L:
        if o.type != "MESH" or k != "pesos":
            continue
        G = {g.index: su[g.name] for g in o.vertex_groups if g.name in su}
        if not G:
            continue
        M = np.array(o.matrix_world)
        q = []
        for v in o.data.vertices:
            t = sum(g.weight for g in v.groups)
            m = max((g for g in v.groups if g.group in G), key=lambda g: g.weight, default=None)
            if m is None or sum(g.weight for g in v.groups if g.group in G) < 0.5 * t:
                continue
            a, b = G[m.group]
            x = M[:3, :3] @ np.array(v.co) + M[:3, 3]
            u = min(1, max(0, float((x - a) @ (b - a) / max((b - a) @ (b - a), 1e-9))))
            if np.linalg.norm(x - a - u * (b - a)) > 0.12 * al:
                q.append(v.index)
        if q:
            R[o.name] = q
    return R


class Pesos:
    """los pesos de todas las mallas juntas, para corregirlos y poder volver atras"""

    def __init__(self, L, arm):
        self.L = [o for o, k in L if o.type == "MESH" and k == "pesos" and o.vertex_groups]
        self.Z = piezas(self.L)
        self.nom = [b.name for b in arm.data.bones]
        ix = {n: i for i, n in enumerate(self.nom)}
        u = self.Z["u"]
        self.W = np.zeros((len(u), len(ix)), np.float32)
        for (i0, _), o in zip(self.Z["D"], self.L):
            G = {g.index: ix[g.name] for g in o.vertex_groups if g.name in ix}
            for v in o.data.vertices:
                for g in v.groups:
                    if g.group in G:
                        self.W[i0 + v.index, G[g.group]] = g.weight
        t = self.W.sum(1, keepdims=True)
        self.W /= np.where(t > 0, t, 1)
        self.vec = {}
        for a, b in self.Z["ev"].tolist():
            self.vec.setdefault(a, set()).add(b)
            self.vec.setdefault(b, set()).add(a)
        self.nv = np.bincount(u, minlength=self.Z["m"])

    def puntos(self, r):
        for (i0, i1), o in zip(self.Z["D"], self.L):
            if o.name == r["malla"] and r["puntos"] and max(r["puntos"]) < i1 - i0:
                return np.array(r["puntos"]) + i0
        return np.zeros(0, int)

    def junto(self):
        """pesos por posicion: los puntos repetidos en el mismo sitio valen como uno"""
        w = np.zeros((self.Z["m"], self.W.shape[1]), np.float32)
        np.add.at(w, self.Z["u"], self.W)
        return w / self.nv[:, None]

    def guardar(self, W, v):
        """escribe los pesos nuevos W en los puntos v (indices de todas las mallas juntas)"""
        for (i0, i1), o in zip(self.Z["D"], self.L):
            for i in v[(v >= i0) & (v < i1)].tolist():
                w = W[i]
                k = [j for j in np.argsort(-w)[:4].tolist() if w[j] > 0.004]
                t = float(sum(w[j] for j in k))
                if not k:
                    continue
                for g in [g.group for g in o.data.vertices[i - i0].groups]:
                    if o.vertex_groups[g].name in self.nom:
                        o.vertex_groups[g].remove([i - i0])
                for j in k:
                    g = o.vertex_groups.get(self.nom[j]) or o.vertex_groups.new(name=self.nom[j])
                    g.add([i - i0], float(w[j]) / t, "REPLACE")
            o.data.update()
        self.W[v] = W[v]


def arreglar_sueltos(P, L, arm, H):
    """el pelo va con la cabeza; lo demas copia a la superficie sana mas cercana"""
    from mathutils.kdtree import KDTree

    F = perdidos(L, arm, H)
    if not F:
        return 0
    Z, u, pu = P.Z, P.Z["u"], P.Z["pu"]
    v = np.concatenate([np.array(F[o.name]) + i0 for (i0, _), o in zip(Z["D"], P.L) if o.name in F])
    W = P.W.copy()
    ma = np.zeros(Z["m"], bool)
    ma[u[v]] = True
    ju = P.junto()
    ju[ma] = 0
    hum = [i for i, n in enumerate(P.nom) if n in set(H.values())]
    cz = arm.matrix_world @ arm.data.bones[H["head"]].head_local if "head" in H else None
    pelo = Z["pelo"] & (pu[:, 2] > cz.z - 0.35 * Z["H"]) if cz else Z["pelo"] & False
    ca = P.nom.index(H["head"]) if cz else 0
    sano = np.flatnonzero(~ma & ~Z["pelo"] & (ju[:, hum].sum(1) > 0.5))
    if not len(sano):
        return 0
    sano = sano[:: max(1, len(sano) // 40000)]
    k = KDTree(len(sano))
    for i in sano.tolist():
        k.insert(pu[i], i)
    k.balance()
    inv = {n: h for h, n in H.items()}
    A, B = [], []
    for i in hum:  # cada hueso llega hasta el siguiente del cuerpo
        b = arm.data.bones[P.nom[i]]
        l, q = partir(inv[b.name])
        t = H.get(l + SIGUE[q]) if q in SIGUE else None
        A.append(arm.matrix_world @ b.head_local)
        B.append(arm.matrix_world @ (arm.data.bones[t].head_local if t else b.tail_local))
    A, B = np.array(A), np.array(B)

    def hueso_cerca(x):
        t = np.clip(((x - A) * (B - A)).sum(1) / np.maximum(((B - A) ** 2).sum(1), 1e-9), 0, 1)
        g = 1 / (np.linalg.norm(x - A - t[:, None] * (B - A), axis=1) + 0.004 * Z["H"]) ** 5
        return g / g.sum()

    for c in np.unique(Z["isla"][ma]):
        j = np.flatnonzero((Z["isla"] == c) & ma)
        if pelo[j].mean() > 0.5:
            ju[j] = 0
            ju[j, ca] = 1
            continue
        for i in j.tolist():
            e = k.find_n(pu[i], 4)
            if e[0][2] > 0.04 * Z["H"]:  # no hay piel sana cerca (un brazo entero suelto): va con los huesos que tiene al lado
                g = hueso_cerca(pu[i])
                ju[i] = 0
                ju[i, hum] = g
                continue
            g = np.array([1 / (d + 0.002 * Z["H"]) for _c, _i, d in e])
            ju[i] = (ju[[x for _c, x, _d in e]] * (g / g.sum())[:, None]).sum(0)
        if np.linalg.norm(np.ptp(pu[Z["isla"] == c], axis=0)) < 0.13 * Z["H"] and ma[Z["isla"] == c].all():
            ju[j] = ju[j].mean(0)  # una pieza chica entera es rigida
    W[v] = ju[u[v]]
    P.guardar(W, v)
    return len(v)


def arreglar_costuras(P, R, arm, H):
    """costuras: los puntos que estan en el mismo sitio se mueven igual.   Partes que siguen a otra: se les quita ese hueso"""
    Z, u = P.Z, P.Z["u"]
    W = P.W.copy()
    toc = []
    ab = [P.puntos(r) for r in R if r["tipo"] == "abre"]
    if ab:
        g = np.unique(np.rint(Z["V"] / (0.0006 * Z["H"])).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
        x = np.unique(g[np.concatenate(ab)])
        v = np.flatnonzero(np.isin(g, x))
        s_ = np.zeros((g.max() + 1, W.shape[1]), np.float32)
        np.add.at(s_, g[v], W[v])
        W[v] = s_[g[v]] / np.maximum(np.bincount(g, minlength=len(s_))[g[v]], 1)[:, None]
        toc.append(v)
    inv = {n: h for h, n in H.items()}
    for r in R:
        if r["tipo"] != "sigue":
            continue
        v = P.puntos(r)
        if not len(v):
            continue
        v = np.flatnonzero(np.isin(u, u[v]))
        mv = {H[h] for h in poses_prueba()[r["pose"]][1] if h in H}
        malo = [
            i
            for i, n in enumerate(P.nom)
            if n in mv or any(p.name in mv for p in arm.data.bones[n].parent_recursive if n in arm.data.bones)
        ]
        q = W[np.ix_(v, malo)].copy()
        W[np.ix_(v, malo)] = 0
        for c, i in enumerate(malo):  # si era de una pierna y sigue a la otra, pasa a la suya
            l, k = partir(inv.get(P.nom[i], ""))
            o = {"left": "right", "right": "left"}.get(l)
            if o and o + k in H and o == {"izquierda": "right", "derecha": "left"}.get(r["pose"]):
                W[v, P.nom.index(H[o + k])] += q[:, c]
        t = W[v].sum(1)
        ok = t > 0.1
        W[v[ok]] /= t[ok, None]
        W[v[~ok]] = P.W[v[~ok]]
        toc.append(v[ok])
    if toc:
        v = np.unique(np.concatenate(toc))
        P.guardar(W, v)


def arreglar_estirones(P, R, vueltas):
    """reparte el doblez entre mas puntos alrededor de donde se estira"""
    v = [P.puntos(r) for r in R if r["tipo"] == "estira"]
    v = np.unique(P.Z["u"][np.concatenate(v)]) if v else np.zeros(0, int)
    if not len(v):
        return
    z = set(v.tolist())
    for _ in range(3):
        z |= {k for i in z for k in P.vec.get(i, ())}
    ju = P.junto()
    z = [i for i in z if P.vec.get(i)]
    for _ in range(vueltas):
        n = [0.4 * ju[i] + 0.6 * ju[list(P.vec[i])].mean(0) for i in z]
        for i, y in zip(z, n):
            ju[i] = y
    ma = np.zeros(P.Z["m"], bool)
    ma[z] = True
    v = np.flatnonzero(ma[P.Z["u"]])
    W = P.W.copy()
    W[v] = ju[P.Z["u"][v]]
    P.guardar(W, v)


class VU_OT_arreglar(bpy.types.Operator):
    bl_idname = "vrm_uni.arreglar"
    bl_label = "Arreglar lo que se pueda"
    bl_description = (
        "Corrige los pesos donde la revisión encontró fallas y vuelve a probar. "
        "Solo deja los cambios que mejoran. No cambia la forma del modelo. Se deshace con Ctrl+Z"
    )
    bl_options = {"UNDO"}

    def execute(self, c):
        s = c.scene.vrm_uni
        if not s.arm:
            self.report({"ERROR"}, traduce("Pulsa Detectar primero"))
            return {"CANCELLED"}
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        quitar_pose(c, s.arm)
        if c.window:
            c.window.cursor_set("WAIT")
        nota = lambda R: sum(max([r["x"] for r in R if r["zona"] == z] or [0]) for z in ZONAS)
        nivel = lambda R, z: (lambda x: 2 if x >= 2.4 else 1 if x >= 1 else 0)(max([r["x"] for r in R if r["zona"] == z] or [0]))
        T = []
        try:
            L, H, _c, _p = analizar(s, ajustes(s)["huesos"])
            AVISOS.clear()
            if c.scene.get("vrm_origen") and os.path.isfile(c.scene["vrm_origen"]):
                M = {x.material for o, _ in L for x in o.material_slots if x.material}
                buscar_texturas(
                    [n.image for m in M if m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image],
                    c.scene["vrm_origen"],
                )
                poner_texturas(M, c.scene["vrm_origen"])
                T += [a for a in AVISOS if a.startswith(traduce("Puse las texturas de: %s").split("%")[0])]
            P = Pesos(L, s.arm)
            R0 = R = lanzar(c, "", "0", True)
            n = arreglar_sueltos(P, L, s.arm, H)
            if n:
                T.append(traduce("%d puntos sueltos ya siguen al cuerpo") % n)
                R = lanzar(c, "", "0", True)

            def probar(f):
                nonlocal R
                W = P.W.copy()
                f()
                v = np.flatnonzero((W != P.W).any(1))
                if not len(v):
                    return False
                N = lanzar(c, "", "0", True)
                if nota(N) < nota(R) - 0.05 and not any(nivel(N, z) > nivel(R, z) for z in ZONAS):
                    R = N
                    return True
                P.guardar(W, v)
                return False

            for _ in range(2):
                a = nota(R)
                if any(r["tipo"] != "estira" for r in R):
                    probar(lambda: arreglar_costuras(P, R, s.arm, H))
                for vu in (6, 12, 25):
                    if not any(r["tipo"] == "estira" for r in R):
                        break
                    probar(lambda: arreglar_estirones(P, R, vu))
                if not R or nota(R) > a - 0.05:
                    break
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            if c.window:
                c.window.cursor_set("DEFAULT")
        bien = [z for z in ZONAS if nivel(R0, z) and not nivel(R, z)]
        mejor = [
            z
            for z in ZONAS
            if nivel(R, z) and max(r["x"] for r in R0 + R if r["zona"] == z) > max(r["x"] for r in R if r["zona"] == z) + 0.05
        ]
        queda = [z for z in ZONAS if nivel(R, z) and z not in mejor]
        for t, q in (("Arreglado: %s", bien), ("Mejoró, pero revísalo: %s", mejor), ("No pude arreglarlo solo: %s", queda)):
            if q:
                T.append(traduce(t) % ", ".join(traduce(ZONAS[z]).lower() for z in q))
        llenar_zonas(s, R)
        s.arreglable = False
        s.informe = "\n".join(T or [traduce("No había nada que arreglar")])
        self.report({"INFO"}, T[0] if T else traduce("No había nada que arreglar"))
        return {"FINISHED"}


class VU_OT_revisar(bpy.types.Operator):
    bl_idname = "vrm_uni.revisar"
    bl_label = "Revisar"
    bl_description = "Dice qué va a salir, dobla el modelo en 8 poses y avisa dónde se rompe. No exporta nada"

    def execute(self, c):
        s = c.scene.vrm_uni
        s.arreglable = False
        try:
            if not s.arm:
                bpy.ops.vrm_uni.detectar()
            L, H, cand, pad = analizar(s, ajustes(s)["huesos"])
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        F, _ = fisicas(s.arm, cand, pad, H, s.fis_auto)
        K = claves(L) + list(caritas(L))
        E = [n for n, p, k in expresiones(K, ajustes(s)["expr"]) if k]
        for m in {x.material for o, _ in L for x in o.material_slots if x.material}:
            r = mirar_material(m)
            if r["img"] and not r["img"].size[0]:
                avisar(traduce("No encuentro la imagen ") + r["img"].name)
        T = [
            traduce("Mallas (%d): %s") % (len(L), ", ".join(o.name for o, _ in L[:8]) + (" ..." if len(L) > 8 else "")),
            traduce("Huesos humanos: %d") % len(H),
            traduce("Expresiones: %d") % len(E),
            traduce("Físicas: ")
            + (", ".join("%s x%d" % (traduce(TIPOS[t][0]), len(b)) for t, b in F.items()) or traduce("ninguna")),
        ]
        f = faltan(H)
        if f:
            T.append(traduce("! FALTAN: ") + ", ".join(map(bonito, f)))
        if "Blink" not in E:
            T.append(traduce("! No hay parpadeo: necesita una shape key"))
        if "A" not in E:
            T.append(traduce("! No hay boca A: necesita una shape key"))
        av = list(AVISOS)
        ver_que_trae(c, s, L, H, pad, cand, True)
        for n, k in perdidos(L, s.arm, H).items():
            av.append(traduce("%d puntos de %s no siguen a ningún hueso del cuerpo. Pulsa Arreglar") % (len(k), n))
            s.arreglable = True
        s.zonas.clear()
        if not f:
            if c.window:
                c.window.cursor_set("WAIT")
            try:
                llenar_zonas(s, lanzar(c, "", "0", True))
            except Exception as e:  # si la prueba falla, el resto del informe igual sirve
                s.zonas.clear()
                av.append(traduce("No pude probar el movimiento: %s") % e)
            finally:
                if c.window:
                    c.window.cursor_set("DEFAULT")
        s.informe = "\n".join(T + ["! " + a for a in av])
        return {"FINISHED"}


def posar(c, arm, H, pose):
    """pone el esqueleto en una pose de prueba.   Guarda la anterior para poder volver"""
    from mathutils import Matrix, Vector

    quitar_pose(c, arm)
    arm["vrm_pose"] = json.dumps({p.name: [x for f in p.matrix_basis for x in f] for p in arm.pose.bones})
    arm.data.pose_position = "POSE"
    for p in arm.pose.bones:
        p.matrix_basis.identity()
    c.view_layer.update()
    M = arm.matrix_world
    pos = lambda h: np.array(M @ arm.pose.bones[H[h]].head)
    v = pos("leftUpperArm") - pos("rightUpperArm")
    G = giro_eje("z", math.degrees(math.atan2(v[1], v[0])))
    mv = poses_prueba()[pose][1]
    movio = False
    for h in ("spine", "chest", "neck", "head", *[l + k for l in ("left", "right") for k in SIGUE]):
        if h not in mv or h not in H or H[h] not in arm.pose.bones:
            continue
        a = pos(h)
        if isinstance(mv[h][0], str):
            r = G @ giro_eje(*mv[h]) @ G.T
        else:
            l, k = partir(h)
            r = rot_entre(pos(l + SIGUE[k]) - a, G @ np.array(mv[h], float))
        X = Matrix.Translation(Vector(a)) @ Matrix(r.tolist()).to_4x4() @ Matrix.Translation(-Vector(a))
        p = arm.pose.bones[H[h]]
        antes = p.matrix.copy()
        p.matrix = M.inverted() @ X @ M @ p.matrix
        c.view_layer.update()
        movio |= any(abs(a_ - b_) > 1e-3 for f, g in zip(antes, p.matrix) for a_, b_ in zip(f, g))
    return movio


def quitar_pose(c, arm):
    from mathutils import Matrix

    if "vrm_pose" not in arm:
        return
    for n, m in json.loads(arm["vrm_pose"]).items():
        if n in arm.pose.bones:
            arm.pose.bones[n].matrix_basis = Matrix([m[i : i + 4] for i in range(0, 16, 4)])
    del arm["vrm_pose"]
    c.view_layer.update()


class VU_OT_ver(bpy.types.Operator):
    bl_idname = "vrm_uni.ver"
    bl_label = "Ver"
    bl_description = "Pone al modelo en la pose donde falla y selecciona los puntos con problemas"
    bl_options = {"UNDO"}
    zona: StringProperty()

    def execute(self, c):
        s = c.scene.vrm_uni
        if not s.arm:
            self.report({"ERROR"}, traduce("Pulsa Detectar primero"))
            return {"CANCELLED"}
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        z = s.zonas.get(self.zona)
        if not z:
            quitar_pose(c, s.arm)
            return {"FINISHED"}
        try:
            H = analizar(s, ajustes(s)["huesos"])[1]
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        if not posar(c, s.arm, H, z.pose):
            self.report({"WARNING"}, traduce("Este rig se mueve con controles: haz tú la pose para verlo"))
        o = c.scene.objects.get(z.malla)
        if o and o.type == "MESH" and o.visible_get():
            for x in c.selected_objects:
                x.select_set(False)
            o.select_set(True)
            c.view_layer.objects.active = o
            q = json.loads(z.puntos)
            if q and max(q) < len(o.data.vertices):
                me = o.data
                me.polygons.foreach_set("select", np.zeros(len(me.polygons), bool))
                me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
                b = np.zeros(len(me.vertices), bool)
                b[q] = True
                me.vertices.foreach_set("select", b)
        self.report({"INFO"}, traduce(ZONAS[z.name]) + ": " + z.texto)
        return {"FINISHED"}


class VU_OT_marcar(bpy.types.Operator):
    bl_idname = "vrm_uni.marcar"
    bl_label = "Marcar física"
    bl_description = "Marca los huesos seleccionados y todos sus hijos"
    bl_options = {"UNDO"}
    tipo: StringProperty()

    def execute(self, c):
        b = [p.bone for p in (c.selected_pose_bones or [])]
        if not b:
            self.report({"ERROR"}, traduce("Entra a Pose Mode y selecciona el primer hueso de la cadena"))
            return {"CANCELLED"}
        n = 0
        for x in {y for q in b for y in [q, *q.children_recursive]}:
            x["vrm_fisica"] = self.tipo
            n += 1
        self.report(
            {"INFO"},
            traduce("%d huesos: %s") % (n, traduce(TIPOS[self.tipo][0]) if self.tipo in TIPOS else traduce("sin física")),
        )
        return {"FINISHED"}


class VU_OT_pose(bpy.types.Operator):
    bl_idname = "vrm_uni.pose_expresion"
    bl_label = "Pose a expresión"
    bl_description = "Convierte la pose actual (por ejemplo de la cara) en una shape key"
    bl_options = {"UNDO"}
    nombre: StringProperty(
        name="Nombre", default="joy", description="joy, angry, sorrow, blink, A, I, U, E, O... o el que quieras"
    )

    def invoke(self, c, e):
        return c.window_manager.invoke_props_dialog(self)

    def execute(self, c):
        s = c.scene.vrm_uni
        try:
            a = s.arm or elegir(c)
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        n = 0

        def co(o):
            dg = c.evaluated_depsgraph_get()
            m = o.evaluated_get(dg).data
            r = np.empty(len(m.vertices) * 3, np.float32)
            m.vertices.foreach_get("co", r)
            return r.reshape(-1, 3)

        for o, k in mallas_de(a):
            if k != "pesos":
                continue
            otros = [(m, m.show_viewport) for m in o.modifiers if m.type != "ARMATURE"]
            sk = o.data.shape_keys
            v = [(q, q.value) for q in sk.key_blocks[1:]] if sk else []
            for m, _ in otros:
                m.show_viewport = False
            for q, _ in v:
                q.value = 0
            arms = [m for m in o.modifiers if m.type == "ARMATURE"]
            c.view_layer.update()
            p1 = co(o)
            ve = [m.show_viewport for m in arms]
            for m in arms:
                m.show_viewport = False
            c.view_layer.update()
            p0 = co(o)
            for m, x in zip(arms, ve):
                m.show_viewport = x
            for m, x in otros:
                m.show_viewport = x
            for q, x in v:
                q.value = x
            if len(p0) != len(p1) or len(p0) != len(o.data.vertices) or np.abs(p1 - p0).max() < 1e-5:
                continue
            if not o.data.shape_keys:
                o.shape_key_add(name="Basis", from_mix=False)
            kb = o.data.shape_keys.key_blocks
            q = kb.get(self.nombre) or o.shape_key_add(name=self.nombre, from_mix=False)
            b = np.empty(len(p0) * 3, np.float32)
            kb[0].data.foreach_get("co", b)
            q.data.foreach_set("co", (b.reshape(-1, 3) + p1 - p0).ravel())
            q.value = 0
            n += 1
            o.data.update()
        self.report(
            {"INFO"} if n else {"WARNING"},
            (
                traduce('"%s" guardada en %d mallas. Ahora regresa los huesos a su lugar (Alt+G, Alt+R, Alt+S) y pulsa Detectar')
                % (self.nombre, n)
                if n
                else traduce("La pose no mueve ninguna malla")
            ),
        )
        return {"FINISHED"}


class VU_OT_hoja(bpy.types.Operator):
    bl_idname = "vrm_uni.hoja"
    bl_label = "Hoja de caras"
    bl_description = "Para texturas con muchas caras pintadas: en Edit Mode selecciona las caras (polígonos) de los ojos o la boca y dime cada cuántos píxeles está el siguiente dibujo"
    bl_options = {"REGISTER", "UNDO"}
    nombre: StringProperty(name="Nombre", default="Ojos")
    px: FloatProperty(name="Paso a la derecha (px)", default=64, min=0)
    py: FloatProperty(name="Paso hacia abajo (px)", default=64, min=0)
    columnas: bpy.props.IntProperty(name="Dibujos por fila", default=4, min=1)
    total: bpy.props.IntProperty(name="Dibujos en total", default=4, min=2, max=64)

    def invoke(self, c, e):
        return c.window_manager.invoke_props_dialog(self)

    def execute(self, c):
        o = c.object
        s = c.scene.vrm_uni
        if not o or o.type != "MESH" or o.mode != "EDIT":
            self.report({"ERROR"}, traduce("Entra a Edit Mode y selecciona los polígonos de la cara"))
            return {"CANCELLED"}
        bpy.ops.object.mode_set(mode="OBJECT")
        ps = [p.index for p in o.data.polygons if p.select]
        try:
            if not ps:
                raise Aviso(traduce("No hay polígonos seleccionados"))
            crear_hoja(o, ps, o.find_armature() or s.arm or o, self.nombre, self.px, self.py, self.columnas, self.total)
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            bpy.ops.object.mode_set(mode="EDIT")
        self.report(
            {"INFO"}, traduce('Listo: "%s 1" a "%s %d" ya se pueden usar en Expresiones') % (self.nombre, self.nombre, self.total)
        )
        return {"FINISHED"}


def carpetas_de(ruta):
    d0 = os.path.dirname(os.path.abspath(ruta))
    return [d0] + [
        os.path.join(b, x)
        for b in (d0, os.path.dirname(d0))
        for x in sorted(os.listdir(b))
        if os.path.isdir(os.path.join(b, x)) and re.search(r"tex|image|map|material|skin|source", x, re.I)
    ]


def poner_texturas(mats, ruta):
    """materiales que llegan sin imagen: si al lado hay una con su nombre (Femme_Tail_BaseColor.png para 'Tail'), se la pone"""
    mats = [m for m in mats if m and m.node_tree and not any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)]
    if not mats:
        return
    fin = r"(base[ _-]?colou?r|diffuse|albedo|colou?r|diff|alb|col|bc|d)$"
    C = []
    for d in carpetas_de(ruta):
        for f in sorted(os.listdir(d)):
            t, x = os.path.splitext(f.lower())
            if x not in (".png", ".jpg", ".jpeg", ".tga", ".bmp", ".tif", ".tiff", ".webp") or re.search(
                r"normal|rough|metal|specul|height|emiss|opacity|occlu|displac|[ _-](ao|orm|nrm|n|r|m)$", t
            ):
                continue
            k = re.sub(r"[ _.-]*" + fin, "", t) or t
            C.append((re.sub(r"[^a-z0-9]", "", k), [p for p in re.split(r"[ _.-]+", k) if p], os.path.join(d, f)))
    ok, sin = [], []
    for m in mats:
        n = re.sub(r"[^a-z0-9]", "", re.sub(r"\.\d{3}$", "", m.name.lower()))
        e = [c for c in C if c[0] == n] or [c for c in C if c[1] and c[1][-1] == n]
        bs = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if not n or not bs or not e or len({os.path.basename(c[2]) for c in e}) > 1:
            sin.append(m.name)
            continue
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(e[0][2], check_existing=True)
        t.location = (bs.location.x - 320, bs.location.y)
        m.node_tree.links.new(t.outputs["Color"], bs.inputs["Base Color"])
        ok.append(m.name)
    if ok:
        avisar(traduce("Puse las texturas de: %s") % ", ".join(ok))
        if sin:
            avisar(traduce("Sin textura: %s") % ", ".join(sin))


def buscar_texturas(imagenes, ruta):
    """las descargas suelen traer el modelo en 'source' y las texturas en 'textures', con el nombre un poco cambiado"""
    import difflib

    lim = lambda t: re.sub(
        r"[^a-z0-9]",
        "",
        re.sub(r"(\.(png|jpe?g|tga|bmp|tiff?|webp|dds|psd))?(\.\d{3})?$", "", t.replace("\\", "/").split("/")[-1].lower()),
    )
    falta = []
    for i in imagenes:
        if i.source != "FILE" or i.packed_file or os.path.isfile(bpy.path.abspath(i.filepath)):
            continue
        falta.append(i)
    if not falta:
        return
    C = {}
    for d in carpetas_de(ruta):
        for f in sorted(os.listdir(d)):
            if re.search(r"\.(png|jpe?g|tga|bmp|tiff?|webp)$", f, re.I):
                C.setdefault(lim(f), os.path.join(d, f))
    n = 0
    for i in falta:
        k = [lim(i.filepath or i.name), lim(i.name)]
        e = next((C[x] for x in k if x in C), None)
        if not e:
            m = difflib.get_close_matches(k[0], list(C), 1, 0.82) or difflib.get_close_matches(k[1], list(C), 1, 0.82)
            e = C[m[0]] if m else None
        if e:
            i.filepath = e
            i.reload()
            n += 1
        else:
            avisar(traduce('No encuentro la textura "%s": ponla junto al modelo') % i.name)
    if n:
        print("TEXTURAS encontradas por parecido:", n)


class VU_OT_dae(bpy.types.Operator):
    bl_idname = "vrm_uni.dae"
    bl_label = "Abrir modelo"
    bl_description = "Abre .dae, .obj, .fbx o .glb. Si viene en varios archivos, selecciónalos todos juntos"
    bl_options = {"UNDO"}
    filepath: StringProperty(subtype="FILE_PATH")
    directory: StringProperty(subtype="DIR_PATH")
    files: CollectionProperty(type=bpy.types.OperatorFileListElement)
    filter_glob: StringProperty(default="*.dae;*.obj;*.fbx;*.glb;*.gltf", options={"HIDDEN"})
    altura: FloatProperty(name="Altura (m), 0 = automática", default=0, min=0)

    def invoke(self, c, e):
        c.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, c):
        AVISOS.clear()
        s = c.scene.vrm_uni
        F = [os.path.join(self.directory, f.name) for f in self.files if f.name] or [bpy.path.abspath(self.filepath)]
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        antes = set(bpy.data.objects)
        ima = set(bpy.data.images)
        a = None
        try:
            for f in F:
                x = f.lower().rsplit(".", 1)[-1]
                if x == "dae":
                    a = importar_dae(f, self.altura)[0] or a
                elif x == "obj":
                    bpy.ops.wm.obj_import(filepath=f)
                elif x == "fbx":
                    (bpy.ops.wm.fbx_import if hasattr(bpy.types, "WM_OT_fbx_import") else bpy.ops.import_scene.fbx)(filepath=f)
                elif x in ("glb", "gltf"):
                    bpy.ops.import_scene.gltf(filepath=f)
                else:
                    raise Aviso(traduce("No conozco archivos .") + x)
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        except Exception as e:
            import traceback

            traceback.print_exc()
            self.report({"ERROR"}, traduce("No pude abrirlo: %s") % e)
            return {"CANCELLED"}
        try:
            buscar_texturas([i for i in bpy.data.images if i not in ima], F[0])
            poner_texturas({m for o in bpy.data.objects if o not in antes and o.type == "MESH" for m in o.data.materials}, F[0])
        except OSError:
            pass
        nu = [o for o in bpy.data.objects if o not in antes]
        a = a or next((o for o in nu if o.type == "ARMATURE"), None)
        c.scene["vrm_origen"] = F[0]
        s.arm = a
        s.informe = ""
        t = ficha(c, a)[0]
        if not s.titulo or s.titulo == s.auto_t:
            s.titulo = s.auto_t = t
        c.view_layer.update()
        zs = [(o.matrix_world @ __import__("mathutils").Vector(b)).z for o in nu if o.type == "MESH" for b in o.bound_box]
        al = max(zs) - min(zs) if zs else 1.5
        if a and self.altura > 0:
            s.altura = self.altura
        elif a and not 0.3 < al < 4:
            s.altura = 1.5
            avisar(traduce("El modelo mide %.1f m: el VRM saldrá de 1.50 m (cámbialo en Altura final)") % al)
        for t in AVISOS:
            self.report({"WARNING"}, t)
        self.report(
            {"INFO"},
            traduce("%d mallas%s")
            % (
                sum(o.type == "MESH" for o in nu),
                traduce(", %d huesos") % len(a.data.bones) if a else traduce(". No trae huesos: pulsa Crear esqueleto"),
            ),
        )
        return {"FINISHED"}


class VU_OT_esqueleto(bpy.types.Operator):
    bl_idname = "vrm_uni.esqueleto"
    bl_label = "Crear esqueleto"
    bl_description = "Para modelos sin huesos: de pie, mirando al frente y con los brazos abiertos"
    bl_options = {"UNDO"}

    def execute(self, c):
        AVISOS.clear()
        s = c.scene.vrm_uni
        L = sueltas(c)
        if not L:
            self.report({"ERROR"}, traduce("No hay mallas sin esqueleto a la vista"))
            return {"CANCELLED"}
        firma = "%d %d" % (len(L), sum(len(o.data.vertices) for o in L))
        if c.scene.get("vrm_insiste") != firma:  # primero avisa; si se pulsa otra vez, lo intenta
            T = dudas(L)
            if T:
                c.scene["vrm_insiste"] = firma
                s.informe = "\n".join(
                    ["! " + t for t in T] + [traduce("Si igual quieres intentarlo, pulsa Crear esqueleto otra vez")]
                )
                self.report({"WARNING"}, T[-1])
                return {"CANCELLED"}
        if c.window:
            c.window.cursor_set("WAIT")
        try:
            s.arm = crear_esqueleto(c, L, ficha(c, None)[0])
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            if c.window:
                c.window.cursor_set("DEFAULT")
        av = list(AVISOS)
        bpy.ops.vrm_uni.detectar()
        s.informe = "\n".join(
            [
                traduce(
                    "Esqueleto creado. Míralo en Edit Mode: si un hueso está mal, muévelo (X Mirror prendido) y pulsa Recalcular pesos"
                )
            ]
            + ["! " + x for x in av]
        )
        return {"FINISHED"}


class VU_OT_cara(bpy.types.Operator):
    bl_idname = "vrm_uni.cara"
    bl_label = "Crear parpadeo y boca"
    bl_description = "Crea parpadeo, vocales, alegría y tristeza. Mueve los párpados y la boca que el modelo ya trae; si no trae, no inventa nada a menos que prendas las casillas de abajo"
    bl_options = {"UNDO"}

    def execute(self, c):
        AVISOS.clear()
        s = c.scene.vrm_uni
        if not s.arm:
            self.report({"ERROR"}, traduce("Pulsa Detectar primero"))
            return {"CANCELLED"}
        if c.window:
            c.window.cursor_set("WAIT")
        try:
            t = crear_cara(c, s.arm, [o for o, k in mallas_de(s.arm) if o.type == "MESH" and k == "pesos"])
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            if c.window:
                c.window.cursor_set("DEFAULT")
        av = list(AVISOS)
        bpy.ops.vrm_uni.detectar()
        s.informe = "\n".join([traduce("Cara: ") + t] + ["! " + x for x in av])
        self.report({"INFO"}, traduce("Cara: ") + t)
        return {"FINISHED"}


HARA = {  # lo que hace cada casilla, a la vista
    "nuevo": "Experimental: puede no calzar. Ctrl+Z",
    "parp_mueve": "Mueve los párpados que ya trae",
    "parp_hoja": "Usa los ojos cerrados de su textura",
    "parp_puesto": "Lo vuelve a crear",
    "parp_nose": "Solo si trae párpados propios",
    "boca_mueve": "Mueve los labios que ya trae",
    "boca_hoja": "Usa las bocas de su textura",
    "boca_puesto": "La vuelve a crear",
    "boca_nose": "Solo si trae labios propios",
    "pelo": "Le crea huesos para que se mueva",
}


class VU_OT_extras(bpy.types.Operator):
    bl_idname = "vrm_uni.extras"
    bl_label = "Agregar lo marcado"
    bl_description = "Agrega al modelo solo lo que marcaste arriba. Se deshace con Ctrl+Z"
    bl_options = {"UNDO"}

    def execute(self, c):
        s = c.scene.vrm_uni
        T = []
        try:
            est = {q: v[0] for q, v in json.loads(s.trae).items() if q in TRAE and v}
        except ValueError:
            est = {}
        for p, q, inv in (("extra_parp", "parp", "parp_nuevo"), ("extra_boca", "boca", "boca_nueva")):
            if est.get(q) == "dibujo":  # ahi solo se ve la casilla de poner algo nuevo
                setattr(s, p, getattr(s, inv))
            elif est.get(q) in ("mueve", "hoja"):  # usa lo suyo, sin inventar
                setattr(s, inv, False)
            elif est.get(q) == "si":  # ya lo trae y su casilla no se ve: no se vuelve a crear
                setattr(s, p, False)
        for si, op in ((s.extra_parp or s.extra_boca, bpy.ops.vrm_uni.cara), (s.extra_pelo, bpy.ops.vrm_uni.pelo)):
            if not si:
                continue
            s.informe = ""
            try:
                op()
            except RuntimeError as e:  # un extra que no se puede no detiene a los demas
                T.append("! " + str(e).replace("Error: ", "").strip())
            if s.informe:
                T.append(s.informe)
        s.informe = "\n".join(T)
        if not T:
            self.report({"WARNING"}, traduce("Marca primero qué quieres agregar"))
            return {"CANCELLED"}
        self.report({"INFO"}, T[0].split("\n")[0])
        return {"FINISHED"}


class VU_OT_pelo(bpy.types.Operator):
    bl_idname = "vrm_uni.pelo"
    bl_label = "Agregar física al pelo"
    bl_description = (
        "Para modelos que ya traen huesos pero no en el pelo: le crea cadenas y reparte sus pesos. El resto no cambia"
    )
    bl_options = {"UNDO"}

    def execute(self, c):
        s = c.scene.vrm_uni
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        try:
            if not s.arm:
                bpy.ops.vrm_uni.detectar()
            H = analizar(s, ajustes(s)["huesos"])[1]
            if "head" not in H:
                raise Aviso(traduce("No encuentro la cabeza: revisa la lista de huesos"))
            quitar_pose(c, s.arm)
            q = s.arm.data.pose_position
            s.arm.data.pose_position = "REST"
            c.view_layer.update()
            L = [o for o, k in mallas_de(s.arm) if o.type == "MESH" and k == "pesos"]
            n, ya = poner_pelo(c, s.arm, L, H)
            s.arm.data.pose_position = q
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        if not n:
            self.report(
                {"WARNING"},
                (
                    traduce("El pelo ya trae sus propios huesos: selecciónalos en Pose Mode y pulsa Pelo")
                    if ya
                    else traduce("No encontré pelo que cuelgue. Ayuda que el material se llame hair o pelo")
                ),
            )
            s.informe = "! " + (
                traduce("El pelo ya trae sus propios huesos: selecciónalos en Pose Mode y pulsa Pelo")
                if ya
                else traduce("No encontré pelo que cuelgue. Ayuda que el material se llame hair o pelo")
            )
            return {"CANCELLED"}
        s.zonas.clear()
        L_, H_, cand, pad = analizar(s, ajustes(s)["huesos"])
        ver_que_trae(c, s, L_, H_, pad, cand)
        s.informe = traduce("Pelo con física: %d cadenas nuevas") % n
        self.report({"INFO"}, s.informe)
        return {"FINISHED"}


class VU_OT_pesos(bpy.types.Operator):
    bl_idname = "vrm_uni.pesos"
    bl_label = "Recalcular pesos"
    bl_description = "Vuelve a repartir los pesos de todas las mallas de este esqueleto. BORRA los pesos anteriores"
    bl_options = {"UNDO"}

    def invoke(self, c, e):
        return c.window_manager.invoke_confirm(self, e)

    def execute(self, c):
        s = c.scene.vrm_uni
        if not s.arm:
            self.report({"ERROR"}, traduce("Elige primero el Armature"))
            return {"CANCELLED"}
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        q = s.arm.data.pose_position
        s.arm.data.pose_position = "REST"
        c.view_layer.update()
        pesar([o for o, k in mallas_de(s.arm) if o.type == "MESH" and k == "pesos"], s.arm)
        s.arm.data.pose_position = q
        self.report({"INFO"}, traduce("Pesos listos"))
        return {"FINISHED"}


def _menu_dae(self, c):
    self.layout.operator("vrm_uni.dae", text=traduce("Modelo para VRM (.dae .obj .fbx .glb)"))


def lanzar(c, salida, formato, probar=False):
    s = c.scene.vrm_uni
    if s.mio and s.autor:
        mi_nombre(s.autor)
    suc = [i.name for i in bpy.data.images if i.is_dirty and i.source == "FILE" and i.users]
    if suc:
        raise Aviso(traduce("Pintaste dentro de Blender y no guardaste la imagen: ") + ", ".join(suc))
    try:
        txt = open(__file__, encoding="utf-8").read()
    except Exception:
        txt = next(t.as_string() for t in bpy.data.texts if MARCA in t.as_string())
    d = tempfile.mkdtemp(prefix="vrmuni_")
    try:
        cop, yo, aj = (os.path.join(d, x) for x in ("copia.blend", "exportar.py", "ajustes.json"))
        open(yo, "w", encoding="utf-8").write(txt)
        json.dump(
            dict(ajustes(s), formato=formato, probar=probar, idioma=IDIOMA[0], arm=s.arm.name, escena=c.scene.name),
            open(aj, "w", encoding="utf-8"),
        )
        if c.object and c.object.mode != "OBJECT":
            c.object.update_from_editmode()
        bpy.ops.wm.save_as_mainfile(filepath=cop, copy=True, relative_remap=True, compress=False)
        r = subprocess.run(
            [bpy.app.binary_path, "-b", "--factory-startup", cop, "--python", yo, "--", "VRMUNI", aj, salida],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        log = r.stdout.decode("utf-8", "replace")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(log)
    G = log.splitlines()
    ok = [x for x in G if x.startswith("VRM_OK")]
    if not ok:
        e = [x for x in G if x.startswith("ERROR_VRM")]
        raise Aviso(e[0][10:] if e else traduce("Algo falló. Mira Window > Toggle System Console. ") + " | ".join(G[-3:]))
    if probar:
        return json.loads(next(x for x in G if x.startswith("VRM_PRUEBA "))[11:])
    return ok[0][7:], [x[7:] for x in G if x.startswith("AVISO:")]


from bpy_extras.io_utils import ExportHelper


class VU_OT_exportar(bpy.types.Operator, ExportHelper):
    bl_idname = "vrm_uni.exportar"
    bl_label = "Exportar VRM"
    filename_ext = ".vrm"
    filter_glob: StringProperty(default="*.vrm", options={"HIDDEN"})

    def invoke(self, c, e):
        s = c.scene.vrm_uni
        if not s.arm and "FINISHED" not in bpy.ops.vrm_uni.detectar():
            return {"CANCELLED"}
        self.filepath = os.path.join(
            os.path.dirname(bpy.data.filepath) or os.path.expanduser("~"), re.sub(r"[^\w\- ]", "_", s.titulo or "modelo") + ".vrm"
        )
        return ExportHelper.invoke(self, c, e)

    def execute(self, c):
        s = c.scene.vrm_uni
        if not s.arm:
            bpy.ops.vrm_uni.detectar()
        if c.window:
            c.window.cursor_set("WAIT")
        try:
            ruta = bpy.path.abspath(self.filepath)
            t, av = lanzar(c, ruta, "1" if s.formato == "1" else "0")
            if s.formato == "AMBOS":
                lanzar(c, os.path.splitext(ruta)[0] + "_vrm1.vrm", "1")
                t += " (VRM 0.x + 1.0)"
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            if c.window:
                c.window.cursor_set("DEFAULT")
        s.ultimo = ruta
        s.ultimo1 = os.path.splitext(ruta)[0] + "_vrm1.vrm" if s.formato == "AMBOS" else ""
        s.informe = "\n".join([traduce("LISTO: ") + t] + ["! " + a for a in av])
        self.report({"INFO"}, traduce("VRM listo: ") + t)
        return {"FINISHED"}


# =============================== VRM FORMAT ===============================
class VU_OT_llenar(bpy.types.Operator):
    bl_idname = "vrm_uni.llenar"
    bl_label = "Pasar datos a VRM format"
    bl_description = (
        "Llena los paneles de VRM format con la ficha, los huesos y la física que encontró Model2VRM, para que los cambies antes de exportar. "
        "Si lo pulsas otra vez solo completa lo que esté vacío"
    )
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, c):
        s = c.scene.vrm_uni
        try:
            if not s.arm:
                bpy.ops.vrm_uni.detectar()
            _L, H, _c, _p = analizar(s, {h.name: h.hueso for h in s.huesos if h.hueso})
            llenar_vrm_format(s, H, not s.usar_vf)
            s.usar_vf = True
            nf = llenar_fisica_vf(c, s)
        except Aviso as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        except (AttributeError, TypeError, KeyError) as e:  # otra version de VRM format con otros nombres
            print("VRM format:", e)
            self.report({"ERROR"}, traduce("Esta versión de VRM format guarda sus datos de otra forma: %s") % e)
            return {"CANCELLED"}
        s.usar_vf = True
        c.view_layer.objects.active = s.arm
        s.informe = traduce("Listo: la ficha y los huesos están en los paneles de VRM format. Lo que cambies ahí sale en el VRM")
        s.informe += "\n" + (
            traduce("Física: %d grupos en Spring Bone") % nf
            if nf
            else traduce("Física: ya estaba en Spring Bone") if s.vf_fis else traduce("Física: este modelo no tiene")
        )
        return {"FINISHED"}


class VU_OT_abrir(bpy.types.Operator):
    bl_idname = "vrm_uni.abrir"
    bl_label = "Abrir el VRM en Blender"
    bl_description = (
        "Abre el VRM exportado en una escena aparte, sin tocar tu modelo. "
        "Con la extensión VRM format instalada quedan editables los huesos, expresiones, física y materiales del VRM"
    )
    bl_options = {"REGISTER", "UNDO"}
    ruta: StringProperty(options={"HIDDEN", "SKIP_SAVE"})

    def execute(self, c):
        f = self.ruta or c.scene.vrm_uni.ultimo
        if not os.path.isfile(f):
            self.report({"ERROR"}, traduce("No encuentro el VRM. Expórtalo otra vez"))
            return {"CANCELLED"}
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        de = c.scene
        n = bpy.data.scenes.new("VRM " + os.path.splitext(os.path.basename(f))[0])
        c.window.scene = n
        n.vrm_uni.origen = de.name
        con = hay_vrm_format()
        d = None
        try:
            if con:
                q = bpy.ops.import_scene.vrm(filepath=f)
            else:  # un VRM es un GLB con datos extra: sin VRM format se ve el modelo, pero no esos datos
                d = tempfile.mkdtemp(prefix="vrmuni_")
                g = os.path.join(d, os.path.splitext(os.path.basename(f))[0] + ".glb")
                shutil.copyfile(f, g)
                q = bpy.ops.import_scene.gltf(filepath=g)
        except Exception as e:
            q = {"CANCELLED"}
            self.report({"ERROR"}, traduce("No se pudo abrir el VRM: %s") % str(e).strip().split("\n")[-1])
        finally:
            if d:
                shutil.rmtree(d, ignore_errors=True)
        if "CANCELLED" in q:
            c.window.scene = de
            bpy.data.scenes.remove(n)
            return {"CANCELLED"}
        n.vrm_uni.informe = traduce(
            "Este es el VRM exportado. Sus huesos, expresiones y física se editan en los paneles de VRM format"
            if con
            else "Este es el VRM exportado, solo para verlo. Para editar sus datos instala la extensión VRM format"
        )
        return {"FINISHED"}


class VU_OT_volver(bpy.types.Operator):
    bl_idname = "vrm_uni.volver"
    bl_label = "Volver a mi modelo"
    bl_description = "Regresa a la escena de tu modelo. La del VRM se queda guardada en el archivo"

    def execute(self, c):
        n = bpy.data.scenes.get(c.scene.vrm_uni.origen)
        if not n:
            self.report({"ERROR"}, traduce("Ya no existe la escena de tu modelo"))
            return {"CANCELLED"}
        if c.object and c.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        c.window.scene = n
        return {"FINISHED"}


class VU_PT_panel(bpy.types.Panel):
    bl_label = "Model2VRM"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "VRM"

    def informe(self, c, l, s):
        if s.informe:
            b = l.box().column(align=True)
            ancho = max(24, int(c.region.width / 7.5))
            for t in s.informe.split("\n"):
                mal = t.startswith("! ")
                t = t[2:] if mal else t
                p = 1
                while t:
                    k = t if len(t) <= ancho else t[: (t.rfind(" ", 0, ancho) + 1) or ancho]
                    t = t[len(k) :]
                    b.label(text=k, icon="ERROR" if mal and p else "NONE" if not mal else "BLANK1")
                    p = 0

    def draw(self, c):
        l = self.layout
        s = c.scene.vrm_uni
        if s.origen:  # la escena donde se abrio el VRM exportado
            q = l.column(align=True)
            q.scale_y = 1.3
            q.operator("vrm_uni.volver", icon="LOOP_BACK", text=traduce("Volver a mi modelo"))
            if hasattr(bpy.types, "WM_OT_vrm_validator") or hasattr(bpy.types, "VRM_OT_model_validate"):
                q.operator("vrm.model_validate", icon="CHECKMARK", text=traduce("Revisar con VRM format"))
            self.informe(c, l, s)
            return
        l.operator("vrm_uni.dae", icon="IMPORT")
        (l.operator("vrm_uni.esqueleto", icon="ARMATURE_DATA"), l.prop(s, "colgantes")) if sueltas(c) else None
        l.prop(s, "arm")
        q = l.column(align=True)
        q.scale_y = 1.3
        q.operator("vrm_uni.detectar", icon="VIEWZOOM", text=traduce("1. Detectar"))
        q.operator("vrm_uni.revisar", icon="CHECKMARK", text=traduce("2. Revisar"))
        q.operator("vrm_uni.exportar", icon="EXPORT", text=traduce("3. Exportar VRM"))
        l.prop(s, "formato")
        if s.arm and hay_vrm_format():
            q = l.column(align=True)
            q.operator("vrm_uni.llenar", icon="FORWARD", text=traduce("Pasar datos a VRM format"))
            if s.usar_vf:
                q.prop(s, "usar_vf")
        self.informe(c, l, s)
        if s.ultimo:
            q = l.column(align=True)
            q.operator("vrm_uni.abrir", icon="SCENE_DATA", text=traduce("Abrir el VRM en Blender")).ruta = s.ultimo
            if s.ultimo1:
                q.operator("vrm_uni.abrir", icon="SCENE_DATA", text=traduce("Abrir el VRM 1.0")).ruta = s.ultimo1
        if s.zonas:
            b = l.box().column(align=True)
            b.label(text=traduce("Prueba de movimiento"), icon="POSE_HLT")
            for z in s.zonas:
                r = b.row(align=True)
                e = (("Bien", "STRIP_COLOR_04"), ("Revisar", "STRIP_COLOR_03"), ("Mal", "STRIP_COLOR_01"))[z.nivel]
                n = traduce(ZONAS[z.name])
                r.label(text=n if z.nivel else "%s: %s" % (n, traduce(e[0]).lower()), icon=e[1])
                if z.nivel:
                    r.operator("vrm_uni.ver", text=traduce("Ver"), icon="HIDE_OFF").zona = z.name
                    b.label(text=z.texto, icon="BLANK1")
            if s.arm and "vrm_pose" in s.arm:
                b.operator("vrm_uni.ver", text=traduce("Quitar la pose"), icon="LOOP_BACK").zona = ""
        if s.arreglable or any(z.nivel for z in s.zonas):
            q = l.column()
            q.scale_y = 1.3
            q.operator("vrm_uni.arreglar", icon="MODIFIER", text=traduce("Arreglar lo que se pueda"))

        def sec(p):
            b = l.box()
            b.prop(s, p, icon="TRIA_DOWN" if getattr(s, p) else "TRIA_RIGHT", emboss=False)
            return b.column(align=True) if getattr(s, p) else None

        b = sec("ver_extra") if s.arm else None
        if b:
            try:
                R = json.loads(s.trae)
            except ValueError:
                R = {}
            for q in [q for q in TRAE if q in R]:
                t, ic = TRAE[q][R[q][0]]
                b.label(text=traduce(t) % R[q][1] if "%s" in t else traduce(t), icon=ic)
            est = {q: R[q][0] for q in TRAE if q in R}
            b.separator()
            b.label(text=traduce("Apagado = el modelo sale tal como es"))
            hay = False
            for p, q, inv in (
                ("extra_parp", "parp", "parp_nuevo"),
                ("extra_boca", "boca", "boca_nueva"),
                ("extra_pelo", "pelo", ""),
            ):
                if est.get(q) == "si":  # ya lo trae: no hay nada que elegir
                    continue
                f_ = b.column(align=True)
                solo = est.get(q) == "dibujo" and inv  # nada propio que usar: la unica opcion es poner algo nuevo
                f_.prop(s, inv if solo else p)
                f_.label(
                    text=traduce(HARA["nuevo" if solo else q if q == "pelo" else q + "_" + est.get(q, "nose")]), icon="BLANK1"
                )
                hay |= getattr(s, inv if solo else p)
            f_ = b.column()
            f_.enabled = hay
            f_.operator("vrm_uni.extras", icon="ADD")
        b = sec("ver_huesos")
        if b:
            if not s.huesos:
                b.label(text=traduce("Pulsa Detectar primero"))
            b.prop(s, "ver_dedos")
            b.operator("vrm_uni.pesos", icon="MOD_VERTEX_WEIGHT")
            for h in s.huesos:
                if any(d in h.name for d in DEDOS) and not s.ver_dedos:
                    continue
                r = b.split(factor=0.38)
                r.alert = h.name in OBLIG and h.name not in ("chest", "neck", "spine") and not h.hueso
                r.label(text=bonito(h.name) + (" *" if h.name in OBLIG else ""))
                r.prop(h, "hueso", text="")
        b = sec("ver_expr")
        if b:
            for e in s.expr:
                r = b.split(factor=0.3)
                r.label(text=next(n for p, n, _ in PRE if p == e.name))
                r.prop(e, "clave", text="")
            b.label(text=traduce("Las demás shape keys salen con su nombre"))
            b.operator("vrm_uni.pose_expresion", icon="POSE_HLT")
            b.operator("vrm_uni.hoja", icon="IMAGE_DATA")
        b = sec("ver_fis")
        if b:
            b.prop(s, "fis_auto")
            b.prop(s, "choques")
            b.label(text=traduce("Marcar huesos seleccionados (Pose Mode):"))
            for k, t in TIPOS.items():
                b.operator("vrm_uni.marcar", text=traduce(t[0])).tipo = k
            b.operator("vrm_uni.marcar", text=traduce("Sin física"), icon="X").tipo = "NO"
        b = sec("ver_aspecto")
        if b:
            for p in (
                "estilo",
                "sombra",
                "contorno",
                "color_contorno",
                "sat",
                "con",
                "tope",
                "altura",
                "tpose",
                "piernas",
                "brazos",
                "respetar",
            ):
                b.prop(s, p)
        b = sec("ver_ficha")
        if b:
            for p in ("titulo", "mio", "autor", "contacto", "version", "foto_auto", "foto", "quien", "comercial"):
                b.prop(s, p)
        l.operator("vrm_uni.idioma", icon="WORLD", emboss=False)


class VU_OT_idioma(bpy.types.Operator):
    bl_idname = "vrm_uni.idioma"
    bl_label = "English / Español"
    bl_description = "Change the language of this panel / Cambia el idioma de este panel"

    def execute(self, c):
        guardar_conf(idioma="en" if IDIOMA[0] == "es" else "es")
        c.scene.vrm_uni.informe = ""
        bpy.app.timers.register(recargar, first_interval=0.05)
        return {"FINISHED"}


def recargar():
    unregister()
    register()


def poner_idioma():
    """traduce nombres, descripciones y listas de las clases antes de registrarlas"""
    IDIOMA[0] = leer_conf().get("idioma") or ("es" if (bpy.app.translations.locale or "").startswith("es") else "en")
    for k in CL:
        if not hasattr(k, "_textos"):
            k._textos = {a: getattr(k, a) for a in ("bl_label", "bl_description") if isinstance(k.__dict__.get(a), str)}
            k._props = {n: dict(p.keywords) for n, p in getattr(k, "__annotations__", {}).items() if hasattr(p, "keywords")}
        for a, t in k._textos.items():
            setattr(k, a, traduce(t))
        for n, q in k._props.items():
            w = k.__annotations__[n].keywords
            for a in ("name", "description"):
                if a in q:
                    w[a] = traduce(q[a])
            if isinstance(q.get("items"), list):
                w["items"] = [(x[0], traduce(x[1]), traduce(x[2])) for x in q["items"]]


CL = (
    VU_OT_idioma,
    VU_hueso,
    VU_expr,
    VU_zona,
    VU_ajustes,
    VU_OT_detectar,
    VU_OT_revisar,
    VU_OT_ver,
    VU_OT_arreglar,
    VU_OT_llenar,
    VU_OT_abrir,
    VU_OT_volver,
    VU_OT_marcar,
    VU_OT_pose,
    VU_OT_hoja,
    VU_OT_dae,
    VU_OT_esqueleto,
    VU_OT_cara,
    VU_OT_extras,
    VU_OT_pelo,
    VU_OT_pesos,
    VU_OT_exportar,
    VU_PT_panel,
)


def register():
    poner_idioma()
    for k in CL:
        bpy.utils.register_class(k)
    bpy.types.Scene.vrm_uni = PointerProperty(type=VU_ajustes)
    bpy.types.TOPBAR_MT_file_import.append(_menu_dae)


def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(_menu_dae)
    del bpy.types.Scene.vrm_uni
    for k in reversed(CL):
        bpy.utils.unregister_class(k)


if __name__ == "__main__":
    if "VRMUNI" in sys.argv:
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
        _a = sys.argv[sys.argv.index("VRMUNI") + 1 :]
        try:
            _s = json.load(open(_a[0], encoding="utf-8"))
            IDIOMA[0] = _s.get("idioma", "en")
            if bpy.context.window:
                bpy.context.window.scene = bpy.data.scenes[_s["escena"]]
            construir(bpy.data.objects[_s["arm"]], _s, _a[1])
        except Aviso as e:
            print("ERROR_VRM", e)
        except Exception:
            import traceback

            traceback.print_exc()
    else:
        register()
