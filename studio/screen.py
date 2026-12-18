"""Make a local, read-only playback page for a project movie and its cues."""

import argparse
import html
from pathlib import Path
from urllib.parse import quote

from .plan import film, local, require


def screen(root, name="Film.mp4"):
    require(Path(name).name == name and name.lower().endswith(".mp4"), "Use an MP4 name in out/")
    movie = local(root, "out/" + name)
    require(movie.is_file(), "Movie missing")
    page = local(root, "out/" + name + ".html")
    data = film(root)
    title = html.escape(data["title"])
    buttons = []
    for row in data["sections"]:
        start = row["start"]
        at = f"{int(start // 60):02}:{int(start % 60):02}"
        label = html.escape(row.get("chapter") or row["id"])
        buttons.append(
            f'<button data-at="{start}">{at} &nbsp; {label}</button>'
            f'<p>{html.escape(row["text"])}</p>'
        )
    page.write_text(
        f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src 'self' file:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>{title}</title>
<style>
body{{background:#10181f;color:#ebf1f3;font:16px/1.5 system-ui;margin:3vw}}
h1{{font-size:1.4rem}}video{{width:100%;max-height:75vh;background:black}}
main{{display:grid;grid-template-columns:2fr 1fr;gap:2rem}}
aside{{max-height:80vh;overflow:auto}}button{{background:#20303b;color:white;
border:0;padding:.6rem;text-align:left;cursor:pointer;width:100%}}
button[aria-current=true]{{color:#ffc479}}p{{margin:.7rem 0 1.5rem}}
@media(max-width:800px){{main{{display:block}}}}
</style>
<h1>{title}</h1><main><section>
<video controls preload="metadata" src="{quote(name,safe='')}"></video>
<div><output>0.000</output> seconds · Playback only · No decision recorded</div>
</section><aside>{''.join(buttons)}</aside></main>
<script>
const player=document.querySelector('video'), cues=[...document.querySelectorAll('button')];
for(const cue of cues) cue.onclick=()=>{{player.currentTime=Number(cue.dataset.at);player.play()}};
player.ontimeupdate=()=>{{
 document.querySelector('output').value=player.currentTime.toFixed(3);
 const current=cues.filter(c=>Number(c.dataset.at)<=player.currentTime).pop();
 for(const cue of cues) cue.setAttribute('aria-current',String(cue===current));
}};
</script>""",
        encoding="utf-8",
    )
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--movie", default="Film.mp4")
    args = parser.parse_args()
    print(screen(args.project, args.movie))
