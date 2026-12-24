![Model2VRM: de modelo 3D a avatar VRM](docs/banner.png)

[English](README.md) · **Español**

# Model2VRM

Un add-on gratis para Blender que convierte un modelo 3D humanoide en un avatar VRM para VSeeFace y otras apps de VTuber.
Si el modelo no trae huesos, se los arma. No necesitas Unity, UniVRM ni internet.

> **Beta.** Funciona con modelos muy distintos, pero no con todos. Revisa siempre el resultado y [reporta](../../issues) los modelos que fallen, por favor.

![Demo: una malla sin huesos recibe esqueleto, cara y empieza a bailar](docs/demo-es.gif)

## Qué hace

- **Abre** `.blend`, `.fbx`, `.obj`, `.dae` y `.glb`, y busca cerca las texturas perdidas.
- **Huesos:** reconoce Mixamo, Rigify, VRoid, Unreal, 3ds Max Biped y rigs sin nombres. Si no hay, crea el esqueleto y los pesos.
- **Cara:** mueve los párpados y labios que tu modelo ya tiene, o usa sus shape keys y hojas de caras.
- **Física:** pelo, faldas, listones, capas y colas, con colisiones con el cuerpo.
- **Exporta:** pose en T, sombra toon, contorno, miniatura y ficha del modelo, en VRM 0.x, VRM 1.0 o los dos a la vez.
- **Tu archivo está a salvo:** la exportación trabaja sobre una copia temporal.

![Expresiones exportadas desde las shape keys del modelo](docs/expressions.png)

## Instalar

Necesitas Blender 4.2 o más nuevo.

1. Descarga `model2vrm-x.x.x.zip` desde [Releases](../../releases). No lo descomprimas.
2. En Blender abre **Edit > Preferences > Get Extensions**.
3. Abre el menú de la flechita de arriba a la derecha, elige **Install from Disk** y escoge el zip.
4. En la vista 3D presiona **N** y abre la pestaña **VRM**. El último botón cambia entre inglés y español.

## Usar

| | Botón | Qué pasa |
|---|---|---|
| 1 | **Abrir modelo** | Carga el archivo. Sáltalo si tu modelo ya está abierto. |
| 2 | **Crear esqueleto** | Solo aparece cuando el modelo no trae huesos. |
| 3 | **Opcionales** | Todo viene apagado. Marca solo lo que quieras agregar y pulsa **Agregar lo marcado**. |
| 4 | **2. Revisar** | Dice qué se va a exportar y hace la prueba de movimiento. |
| 5 | **3. Exportar VRM** | Guarda el `.vrm`. La versión se elige en **Formato**, justo debajo. |

Si tu modelo ya trae huesos, pulsa **1. Detectar** en vez del paso 2.

**Para que salga mejor,** el personaje debe estar de pie, mirando al frente (vista Front) y con los brazos separados del cuerpo, en T o en A.

### La prueba de movimiento

**2. Revisar** dobla una copia de tu modelo en 8 poses: brazos abajo, brazos arriba, codos, agachado, un lado a la vez, cabeza y cintura.
Cada zona del cuerpo sale como **bien**, **revisar** o **mal**. Pulsa **Ver** y Blender pone a tu modelo en la pose que falla, con los puntos del problema seleccionados.

Si algo falla, **Arreglar lo que se pueda** corrige los pesos, vuelve a probar y deja solo los cambios que mejoran. La forma del modelo no cambia, y se deshace con Ctrl+Z.

### Junto con VRM format

Con la extensión [VRM format](https://extensions.blender.org/add-ons/vrm/) instalada, **Pasar datos a VRM format** llena sus paneles **Meta**, **Humanoid** y **Spring Bone** antes de exportar. Cambia ahí lo que quieras y Model2VRM exporta con esos valores.

Después de exportar, **Abrir el VRM en Blender** muestra el resultado en una escena aparte. Si tienes la extensión [VRM format](https://extensions.blender.org/add-ons/vrm/), puedes editar en sus paneles los huesos, expresiones, física y materiales del VRM, y **Revisar con VRM format** corre su propia revisión. Es opcional: Model2VRM exporta sin ella.

Encuentra:

- tela o piel que se estira demasiado,
- costuras que se abren,
- partes que siguen al hueso equivocado, como un cuello de camisa que gira con la cabeza.

No te dice si una pose se ve natural, y se le pueden escapar articulaciones tiesas. Tus ojos tienen la última palabra.

### ¿Qué formato elijo?

- **VRM 0.x** (el normal): es el único que abre VSeeFace, y casi todos los demás programas también lo leen.
- **VRM 1.0**: el estándar nuevo, para programas como Warudo y VNyan.
- **Los dos**: guarda `nombre.vrm` (0.x) y `nombre_vrm1.vrm` (1.0).

## Cómo decide

![Diagrama de las decisiones del add-on](docs/how-it-decides-es.png)

### Opcionales

Si tu modelo no trae algo, Model2VRM no se lo agrega a menos que se lo pidas. En **Opcionales** puedes prender:

- **Parpadeo y boca:** mueve los párpados y labios que el modelo ya trae. Debajo también puedes probar párpados o boca nuevos para caras pintadas.
- **Física en el pelo:** para modelos con huesos cuyo pelo está fijo a la cabeza. Le crea cadenas al pelo que cuelga y no toca lo demás.

Revisa cómo quedan y, si no te gustan, deshaz con Ctrl+Z.

## Límites conocidos

- Los esqueletos que crea no tienen huesos en los dedos.
- A los modelos que ya traen huesos no les agrega huesos nuevos de falda, capa o cola. Sí puedes marcar los que ya tengan como física.
- Los modelos sin huesos deben estar de pie, en T o en A. No puede deshacer una pose dramática.
- Con más de unos 250 mil puntos, crear el esqueleto se vuelve lento. Reduce antes el modelo con Decimate.
- Solo humanoides: nada de cuatro patas.
- Los materiales procedurales, las partículas de pelo y las simulaciones no caben en un VRM. Hornéalos antes.
- Los ojos pintados sobre una superficie curva se quedan fijos.

Si necesitas importar archivos VRM o control manual completo, usa el excelente [VRM Add-on for Blender](https://github.com/saturday06/VRM-Addon-for-Blender).

## Respeta a los artistas

Convierte solo modelos que hiciste tú o que tienes permiso de usar, y lee su licencia antes de usarlos en stream o compartir el resultado.

## Cómo se hizo

Model2VRM lo diseñó y probó [ReeseTart](https://vgen.co/ReeseTart), VTuber y estudiante de diseño de Ecuador. El código se escribió con Claude, una IA de Anthropic, y se refinó modelo por modelo.
Alex, el personaje de las imágenes, es un personaje original de ReeseTart. Las imágenes de Alex no entran en la GPL: todos los derechos reservados.

## Licencia

Código: [GPL-3.0-or-later](LICENSE). Los avatares que exportes son tuyos; esta licencia no se aplica a ellos.
