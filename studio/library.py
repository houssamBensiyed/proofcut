"""Pinned reference material. Lookup is explicit and never selects a treatment."""

import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from .plan import digest, local, read, require
from .spotting import checksum

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / ".visual-library"
INDEX = read(HERE, "visual_catalog")
SOURCES = read(HERE, "visual_sources")
VERSION = digest([INDEX, SOURCES])
SCOPES = {"primary", "supporting", "method", "conditional", "project", "delivery", "incompatible"}


def acquire(repo, cache=None):
    """Fetch the exact Git commit as data. No checkout, hooks, filters or upstream commands."""
    source = SOURCES[repo]
    pin = source["commit"]
    cache = cache or CACHE
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / pin
    if target.exists():
        verify(repo, cache)
        return
    with TemporaryDirectory(dir=cache) as scratch:
        objects = Path(scratch) / "objects.git"
        stage = Path(scratch) / "tree"
        subprocess.run(["git", "init", "--bare", "-q", objects], check=True)
        git = ["git", "-C", str(objects)]
        subprocess.run(
            [*git, "fetch", "-q", "--no-tags", "--depth=1", f"https://github.com/{repo}.git", pin],
            check=True,
        )
        tree = subprocess.check_output([*git, "ls-tree", "-rz", pin]).decode()
        blobs = {}
        for entry in tree.rstrip("\0").split("\0"):
            metadata, path = entry.split("\t", 1)
            mode, kind, oid = metadata.split()
            require(kind == "blob" and mode in ("100644", "100755"), f"Unsupported file {path}")
            blobs[path] = oid
        require(blobs.keys() == source["files"].keys(), f"Source inventory changed for {repo}")
        with subprocess.Popen([*git, "cat-file", "--batch"], stdin=-1, stdout=-1) as reader:
            for path, oid in blobs.items():
                reader.stdin.write((oid + "\n").encode())
                reader.stdin.flush()
                size = int(reader.stdout.readline().split()[2])
                data = reader.stdout.read(size)
                require(reader.stdout.read(1) == b"\n", "Truncated source")
                require(hashlib.sha256(data).hexdigest() == source["files"][path], path)
                dest = local(stage, path)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            reader.stdin.close()
        stage.rename(target)


def verify(repo, cache=None):
    source = SOURCES[repo]
    folder = (cache or CACHE) / source["commit"]
    require(folder.is_dir(), f"Missing {repo}. Run python -m studio library fetch")
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    require(actual == source["files"].keys(), f"Incorrect file inventory for {repo}")
    for path, expected in source["files"].items():
        file = local(folder, path)
        require(checksum(file) == expected, f"Changed pinned source {repo}/{path}")
        if file.name in ("SKILL.md", "STYLE.md"):
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf8")):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                relative = file.parent / unquote(url.path)
                require(
                    relative.resolve().is_relative_to(folder.resolve()) and relative.exists(),
                    f"Unresolved reference {path} → {link}",
                )
    return len(actual)


def resource(key):
    require(key in INDEX["resources"], f"Unknown visual resource {key}")
    record = INDEX["resources"][key]
    source = SOURCES[record["source"]]
    return {
        **record,
        "commit": source["commit"],
        "sha256": source["files"][record["path"]],
        "license": source["license"],
        "notice": source["notice"],
        "root": ".visual-library/" + source["commit"],
    }


def guide(key):
    record = resource(key)
    path = local(CACHE / record["commit"], record["path"])
    require(path.is_file(), f"Missing {key}. Run python -m studio library fetch")
    require(checksum(path) == record["sha256"], f"Changed guide {key}")
    return path


def association(technique, key):
    entry = INDEX["links"][technique].get(key)
    if entry is None:
        return {"status": "unreviewed"}
    return {**entry, "reason": entry.get("reason", INDEX["resources"][key]["description"])}


def lookup(code=None):
    if not code:
        return {
            name: {
                k: row["name"] for k, row in INDEX["techniques"].items() if row["type"] == category
            }
            for category, name in INDEX["types"].items()
        }
    if code in INDEX["techniques"]:
        result = {**INDEX["techniques"][code], "resources": {}, "exclusions": {}}
        for key in INDEX["links"][code]:
            link = association(code, key)
            group = "exclusions" if link["scope"] == "incompatible" else "resources"
            result[group][key] = {"name": INDEX["resources"][key]["name"], **link}
        return result
    return {
        **resource(code),
        "techniques": {
            k: association(k, code) for k, links in INDEX["links"].items() if code in links
        },
    }


def ledger():
    for technique in INDEX["techniques"]:
        for key in INDEX["resources"]:
            yield {"technique": technique, "resource": key, **association(technique, key)}


def check():
    resources = INDEX["resources"]
    expected = {f"{c}{i:02}" for c, n in zip("DAMFS", (20, 25, 15, 8, 8)) for i in range(1, n + 1)}
    require(
        set(INDEX["types"]) == set("DAMFS")
        and set(INDEX["techniques"]) == set(INDEX["links"]) == expected,
        "Invalid technique inventory",
    )
    require(
        len(SOURCES) == 5
        and set(resources)
        == ({f"K{i:02}" for i in range(40)} | {f"{i:03}" for i in range(1, 133)}),
        "Invalid resource inventory",
    )
    require(len({r["id"] for r in resources.values()}) == 172, "Duplicate resource")
    for source in SOURCES.values():
        require(re.fullmatch("[0-9a-f]{40}", source["commit"]), "Invalid source pin")
        require(
            checksum(HERE.parent / source["notice"]) == source["files"]["LICENSE"],
            "Missing or altered license",
        )
    for key in resources:
        item = resource(key)
        require(item["kind"] == ("skill" if key.startswith("K") else "style"), key)
        if item["kind"] == "style":
            require(
                all(item[k] in SOURCES[item["source"]]["files"] for k in ("metadata", "demo")),
                f"Missing style assets {key}",
            )
    for technique, links in INDEX["links"].items():
        require(
            links.keys() <= resources.keys()
            and INDEX["techniques"][technique]["type"] == technique[0],
            f"Invalid links for {technique}",
        )
        for key, link in links.items():
            require(
                link["scope"] in SCOPES
                and link["status"] in ("reviewed", "proposed")
                and association(technique, key)["reason"].strip()
                and (link["status"] != "reviewed" or link.get("reason", "").strip())
                and ("candidate" not in link or link["status"] == "reviewed"),
                f"Invalid {technique}/{key}",
            )
    cells = list(ledger())
    require(
        Counter(x["candidate"] for x in cells if "candidate" in x)
        == {"technical": 42, "style": 12},
        "Incomplete scoped candidate list",
    )
    return dict(Counter(row["status"] for row in cells))


def command(action, key):
    if action == "list":
        for code, item in INDEX["resources"].items():
            print(code, item["kind"], item["name"], item["description"], sep="\t")
    elif action == "read":
        require(key, "Choose a resource ID")
        print(guide(key).read_text(encoding="utf8"))
    elif action == "coverage":
        for row in ledger():
            print(json.dumps(row, ensure_ascii=False))
    else:
        print(json.dumps(check()))
        for repo in SOURCES:
            if action == "fetch":
                acquire(repo)
            print(repo, verify(repo), "verified files")
