# Rendering a documentary shot

The cinema renderer shares one frame loop across real shots and the bundled visual studies. Production starts with an approved timeline. Examples read fixed shot manifests, write only to their own build directories and have no approval or publication side effects.

## Render the references

Use an editable checkout on Linux with Python 3.11 or 3.12, Node 20+, FFmpeg, libx264, AAC, fontconfig and EGL with OpenGL 3.3 and four-sample antialiasing. Mesa software rendering works. On Debian systems the native packages include `libegl1 libgl1-mesa-dri libfontconfig1 ffmpeg`. Run from the checkout root with the virtual environment activated.

```sh
python -m pip install -e .
npm ci
python -m studio reel examples/groove --check
python -m studio reel examples/groove --proof
python -m studio reel examples/groove
python -m studio reel examples/cassini --shot Saturn --proof
python -m studio reel examples/cassini --shot Rings --proof
```

The vinyl study combines a 10-second camera sequence, 15 seconds of motion graphics and a five-second pullback. Look in `examples/groove/build/reel/reel.mp4`. A single shot writes its named MP4. The Cassini reel joins the two 30-second visuals. These examples produce silent pictures by default. They need no API keys. To reproduce the vinyl soundtrack, download the same OpenGameArt excerpt source and supply it to the reel command.

```sh
mkdir -p build
curl -fL https://raw.githubusercontent.com/piotrwozn/vibecoder/69d16c6afc99c331ba4a0692982b2e6bf49e9b02/src/assets/audio/music-out-there.ogg -o build/out-there.ogg
echo '6e02a32d963b84061cdeec66cc852e731e367c93ef572aa169b1baadbcdc20ba  build/out-there.ogg' | sha256sum -c -
python -m studio reel examples/groove --music build/out-there.ogg
```

Music is [Space Music – Out There by yd](https://opengameart.org/content/space-music-out-there), mirrored by [Vibecoder](https://github.com/piotrwozn/vibecoder/blob/69d16c6afc99c331ba4a0692982b2e6bf49e9b02/licenses/CC0-AUDIO-NOTICE.md). The track is illustrative. The stylus diagram uses an exaggerated synthetic wave to explain lateral mono modulation. The red trace shows the principle of transduction, not measured voltage or an analysis of the track.

## Choose a production path

Astra specifies the claim, evidence limits, scale, frame numbers, build instructions and a muted acceptance check for each beat. In the corresponding `techniques.json` row set `"renderer":"cinema"` for layered editorial graphics, dimensioned solids, custom rigid assemblies and physically staged macro views. Set `"renderer":"standard"` for GLB clips, mapped 3D artwork, depth of field, multiple lights or the legacy routes and layer composer. Existing plans without that field retain their previous behavior. For footage and records omit the field.

Work from the sealed shot brief. The worker should compare a small set of reference frames, then encode once. Add a `proof` array of extra local frame numbers to the recipe to inspect contact or a fast transition. At 24 fps the frame after the last key must still be intentional.

```sh
python -m studio clearance "$P"
python -m studio render "$P" "$ID" --check
python -m studio render "$P" "$ID" --proof
python -m studio render "$P" "$ID"
```

The production command writes `shots/ID.mp4` at 1920×1080 and a `shots/ID.render.json` receipt. An unchanged render reuses the clip. Proofs are individual PNGs. The standard 2D and npm 3D entry points also recognize cinema recipes. Use the normal shot record in `shots.json` with offset zero. The picture command checks the clip hash, approved scene and renderer inputs. Rebuild the picture before the sound screenings. Reel music and reference shots never enter production automatically.

## Design an original graphic

Use an annotated storyboard and a single set of palette and type roles for each film. The frame artist designs the layout. The animator copies the approved composition and actual style values into `shots/ID.motion.json` and adds tracks. For example, this 48-frame measurement reveals a dimension and value together. Replace the example number, units, geometry and timing with verified inputs.

```json
{
  "renderer":"cinema", "paper":"paper",
  "layers":[
    {"id":"name","kind":"text","xy":[310,278],"face":"mono","size":34,"tracking":3,"text":"FILM WIDTH"},
    {"id":"width","kind":"counter","xy":[960,570],"face":"tall","size":240,"align":0.5,"range":[0,35],"suffix":" mm"},
    {"id":"measure","kind":"dimension","xy":[960,670],"length":1200,"color":"accent","stroke":5}
  ],
  "tracks":{
    "measure":[{"frame":0,"wipe":0},{"frame":23,"wipe":1}],
    "width":[{"frame":0,"wipe":0},{"frame":23,"wipe":1}]
  },
  "proof":[23]
}
```

- The origin is top left. Coordinates are local to `xy`. List layers from back to front. The layout checks title bounds at render time. Reserve room for captions and the 3D disclosure. Inspect the actual type at the start, midpoint and end.
- Each keyed track starts at frame zero. Use `dx`, `dy`, `scale`, `angle` in degrees, `opacity` and `wipe` in [0,1]. Repeat values on hold keys. Omitted properties reset to defaults. A key with `linear:true` gives constant speed to the next key. Otherwise the studio eases in and out.
- `text` and `counter` use a baseline anchor, size in pixels, alignment from 0 to 1, optional tracking, and a face from `mono, tall, ital, reg, bold, black`. Color accepts hex or `ink, paper, cream, amber, accent`. The plate can be `ink` or `paper`. The counter uses wipe for interpolation. Use integer endpoints, optional `digits` and a suffix. For discrete events show the observed values at their actual times.
- `ellipse`, `arc` and `orbit` use full `size:[width,height]` around the center. Arc and orbit support `start` and `sweep` in degrees. Wipe reveals the path and moves the orbit marker. Use `stroke:0` to fill an ellipse. `dimension` uses a centered length. A `rule` grows rightward from the upper left. A `pulse` expands from its radius. `route` traces local points by distance. Add `marker:12` for a moving endpoint.
- To composite registered artwork, set `art_scene` to this shot ID. Map actual layer names to their current project-relative files under `images`. A layer of kind `image` names the binding in `source` and has an upper left anchor, a pixel size, optional `halftone` pitch in source pixels and a wipe. Preserve the source aspect. Avoid screening archival evidence that needs close reading.
- Optional `"wipes":[{"frame":48,"duration":18,"color":"accent"}]` centers a diagonal wipe on frame 48. Align the same shared element across the cut. Use straight cuts where the relation is obvious.
- See [ink.py](../studio/cinema/ink.py) for the primitives and [groove.py](../studio/cinema/groove.py) for motion derived from one function of time. [Cassini](../studio/cinema/cassini.py) covers etched rings, ledgers of orbital passes, counters, tracking, emphasis, geometric wipes and typography over moving footage. The examples have subject-specific art direction. New content uses the default layout or a separately authored and registered design.

## Stage the geometry

The set artist writes `shots/ID.scene.json` using the same named Three.js objects and local pivot keys as the [standard set](motion.md). The first key of each track is frame zero. Rotations and turns are radians. Use metres consistently across objects, lights and lens keys. The turntable study deliberately uses centimetres for its small parts.

```json
{
  "renderer":"cinema",
  "materials":{
    "metal":{"color":"#a8a9a9","finish":"chrome"},
    "paint":{"color":"#843222","roughness":0.38,"metalness":0.25}
  },
  "objects":[
    {"name":"spindle","shape":"cylinder","size":[0.09,1.5,0.09],"position":[0,0,0],"material":"metal"},
    {"name":"wheel","shape":"group","position":[0,0,0],"keys":[{"frame":0,"linear":true},{"frame":47,"turn":[0,3.14,0]}]},
    {"name":"rim","parent":"wheel","shape":"ring","radius":1,"thickness":0.06,"rotation":[1.5708,0,0],"position":[0,0,0],"material":"metal"},
    {"name":"spoke","parent":"wheel","shape":"tube","radius":0.045,"path":[[-1,0,0],[1,0,0]],"position":[0,0,0],"material":"paint"}
  ]
}
```

Add bevelled boxes, cylinders, ellipsoids, tubes, rings and revolved profiles. Ellipsoid sizes are full diameters. Lathe `profile` is an ordered array of [radius,height] pairs about Y. The renderer supports a generic material color, metalness and roughness. A named finish overrides these with a procedural surface. Choices include foil, gold, copper, brass, chrome, iron, silver, lens, ivory, black, wood, lacquer, dish, vinyl and lamp. A lamp finish is emissive in appearance only. Use the browser path for cast light from multiple fixtures. Layer titles on a reconstruction with the same `layers` and `tracks` fields as a diagram. The approved disclosure is applied automatically.

The lighting artist provides `shots/ID.lights.json`. A key direction points toward the source. Span is the half width of a square shadow volume around center. Frame the contact area closely to preserve shadow resolution.

```json
{"direction":[-0.7,1,0.4],"span":2.2,"center":[0,0,0],"exposure":1.05,"fill":[0.17,0.22,0.26],"color":[1.1,1,0.89]}
```

The camera artist provides `shots/ID.camera.json`. This is a 48-frame example. A single camera path can also use top-level keys. For cuts, each cut starts a new local key sequence. The first cut starts at 0. Roll endpoints are degrees. Glide mixes steady travel with an eased start and stop. This renderer uses sharp optics.

```json
{"cuts":[{"frame":0,"roll":[-3,0],"glide":true,"keys":[
  {"frame":0,"position":[2,1.4,3],"look":[0,0,0],"fov":42,"linear":true},
  {"frame":47,"position":[0.3,2.5,2.3],"look":[0,0,0],"fov":37}
]}]}
```

For more complex objects reuse [the part builders](../tools/designs/parts.mjs). Register reviewed Three.js assemblies in [the compiler](../tools/cinema.mjs). Mark independently moving groups with `userData.moving=true` and derive their complete transform from the local frame. Designers can add an original Python drawing module under `studio/cinema` and register its draw function and source dependencies in `engine.py`. Do not load scripts from project JSON. A new model needs its own surfaces, proportions and motion. Inspect the projection, shadow contact, tracking and readability before judging the result.

## Keeping artwork and timing continuous across cuts

In the vinyl production, the `turntable` model and `playback` diagram share a registered label. Put the current scene ID in `art_scene` and copy the relative `label` file from its approved layer index into `images.label`. The turntable shader maps this texture onto the rotating paper disc. The diagram clips the same file to the printed area.

Use a nonnegative integer `frameOffset` to start partway through the motion. The turntable uses it for platter rotation while each shot keeps its own camera clock. The 360-frame playback diagram can span several scenes. A split into 48, 192 and 120 frames uses offsets of 0, 48 and 240. Each render keeps the same animation clock through the cut. Changing the image bytes, offset or drawing code invalidates that clip's cache.
