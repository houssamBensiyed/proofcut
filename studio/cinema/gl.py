"""Render Three.js rigid mesh batches in an offscreen EGL context."""

import json
import subprocess
import tempfile
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image

from ..plan import require

BASE = Path(__file__).resolve().parents[2]
SHADERS = Path(__file__).parent / "shaders"
QUAD = """#version 330
out vec2 pos;
void main(){pos=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;gl_Position=vec4(pos,0.,1.);}
"""


def compile_set(spec, camera, frames):
    with tempfile.TemporaryDirectory() as tmp:
        job = json.dumps({"spec": spec, "camera": camera, "frames": frames}, allow_nan=False)
        subprocess.run(
            ["node", BASE / "tools/cinema.mjs"], cwd=tmp, input=job, text=True, check=True
        )
        return json.loads((Path(tmp) / "tracks.json").read_text()), (
            Path(tmp) / "mesh.raw"
        ).read_bytes()


def check_light(settings):
    key = np.asarray(settings["direction"], float)
    require(
        key.shape == (3,) and np.isfinite(key).all() and np.linalg.norm(key) > 0,
        "Choose a nonzero light direction",
    )
    require(
        settings["span"] > 0 and settings.get("exposure", 1) > 0,
        "Positive light span and exposure required",
    )


def renderer(spec, camera, lights, count, assets, size=(1920, 1080)):
    check_light(lights)
    tracks, mesh = compile_set(spec, camera, count)
    ctx = gl.create_standalone_context(backend="egl", require=330)

    def program(vs, fs):
        return ctx.program(vertex_shader=vs, fragment_shader=fs)

    def shader(name):
        return (SHADERS / name).read_text()

    planet = spec.get("environment") == "saturn"
    if planet:
        sky = program(QUAD, shader("planet.fs"))
        skyobj = ctx.vertex_array(sky, [])
    surface = program(shader("surface.vs"), shader("surface.fs"))
    post = program(QUAD, shader("final.fs"))
    finish = ctx.vertex_array(post, [])
    depth = program(
        """#version 330
    uniform mat4 lm,world;
    in vec3 p;
    void main(){gl_Position=lm*world*vec4(p,1.);}
    """,
        """#version 330
    void main(){}
    """,
    )
    buf = ctx.buffer(mesh)
    model = ctx.vertex_array(
        surface, [(buf, "3f 3f 2f f 3f 2f", "p", "nm", "tc", "mat", "rgb", "material")]
    )
    occlusion = ctx.vertex_array(depth, [(buf, "3f 44x", "p")])
    slots = [(surface, "foil", (512, 512), "foil", 1)]
    if planet:
        slots.extend(
            [
                (sky, "rings", (8192, 1), "rings", 1),
                (sky, "clouds", (2048, 1024), "sat", 3),
                (sky, "stars", (3072, 1536), "stars", 1),
            ]
        )
    textures = []
    for i, (prog, key, sz, name, ch) in enumerate(slots):
        tex = ctx.texture(sz, ch, (assets / (name + ".raw")).read_bytes())
        tex.build_mipmaps()
        tex.use(i)
        prog[key] = i
        textures.append(tex)
    label_path = assets / "label.png"
    if label_path.is_file():
        with Image.open(label_path) as source:
            label_image = source.convert("RGB")
            label_texture = ctx.texture(label_image.size, 3, label_image.tobytes(), alignment=1)
    else:
        label_texture = ctx.texture((1, 1), 3, bytes([255, 255, 255]))
    label_texture.repeat_x = label_texture.repeat_y = False
    label_texture.build_mipmaps()
    label_texture.use(5)
    surface["labelImage"] = 5
    surface["hasLabel"] = label_path.is_file()
    textures.append(label_texture)
    shadow = ctx.depth_texture((2048, 2048))
    shadow.filter = (gl.LINEAR, gl.LINEAR)
    shadow.repeat_x = shadow.repeat_y = False
    shadow.use(4)
    surface["shadow"] = 4
    shadow_pass = ctx.framebuffer(depth_attachment=shadow)
    color = ctx.texture(size, 4)
    stage = ctx.framebuffer(color, ctx.depth_renderbuffer(size))
    aa = ctx.framebuffer(
        ctx.renderbuffer(size, 4, samples=4), ctx.depth_renderbuffer(size, samples=4)
    )
    frame = ctx.simple_framebuffer(size)
    post["img"] = 6
    span = lights["span"]
    surface["bias"] = span * 0.00115
    surface["exposure"] = lights.get("exposure", 1.0)
    surface["keyColor"] = tuple(lights.get("color", [1.06, 0.977, 0.86]))
    surface["fill"] = tuple(lights.get("fill", [0.117, 0.161, 0.218]))
    center = np.asarray(lights.get("center", [0, 0, 0]), float)

    def unit(x):
        return x / np.linalg.norm(x)

    previous = None

    def draw(index):
        nonlocal previous
        vp, eye, worlds = tracks["samples"][index]

        def submit(program, vao):
            for (first, length), matrix in zip(tracks["batches"], worlds, strict=True):
                program["world"].write(np.asarray(matrix, dtype="f"))
                vao.render(first=first, vertices=length)

        t = index / 24
        opts = {}
        if planet:
            from .saturn import environment

            opts = environment(t * 30 / (count / 24), size[1])
        direction = opts.get("direction", lights["direction"])
        visible = opts.get("visible", True)
        if visible and previous != (direction, worlds):
            previous = (direction, worlds)
            axis = unit(np.array(direction, dtype=float))
            right = unit(np.cross(axis, [0, 1, 0] if abs(axis[1]) < 0.99 else [1, 0, 0]))
            up = np.cross(axis, right)
            lm = np.eye(4, dtype="f")
            lm[:3, :3] = np.array([right / span, up / span, -axis / (span * 3)])
            lm[:3, 3] = -lm[:3, :3] @ center
            for pr in [surface, depth]:
                pr["lm"].write(lm.T.copy())
            surface["lamp"] = tuple(axis)
            shadow_pass.use()
            shadow_pass.clear()
            ctx.enable(gl.DEPTH_TEST)
            submit(depth, occlusion)
        target = aa if visible else stage
        target.use()
        target.clear(*spec.get("background", [0.022, 0.028, 0.046]))
        ctx.disable(gl.DEPTH_TEST)
        if planet:
            for key, val in opts["uniforms"].items():
                sky[key] = val
            skyobj.render(vertices=3)
        if visible:
            ctx.enable(gl.DEPTH_TEST)
            surface["mvp"].write(np.asarray(vp, dtype="f"))
            surface["eye"] = tuple(eye)
            submit(surface, model)
            ctx.copy_framebuffer(stage, aa)
        ctx.disable(gl.DEPTH_TEST)
        frame.use()
        color.use(6)
        color.build_mipmaps(0, 5)
        post["clock"] = t
        post["flash"] = opts.get("flash", 0.0)
        finish.render(vertices=3)
        return (
            np.frombuffer(frame.read(components=4), dtype=np.uint8)
            .reshape(size[1], size[0], 4)[::-1]
            .copy()
        )

    return draw, ctx
