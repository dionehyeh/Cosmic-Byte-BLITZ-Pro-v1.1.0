#!/usr/bin/env python3
"""
Packs app/ (custom/patched sources) + node_modules (from local stock app.asar.bak or app.asar)
into build/app.asar, preserving all app.asar.unpacked entries for native addons.
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(ROOT, "app")
BUILD_DIR = os.path.join(ROOT, "build")
OUT_ASAR = os.path.join(BUILD_DIR, "app.asar")

DEFAULT_BASE_CANDIDATES = [
    os.path.join(ROOT, "vendor", "app.asar"),
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\cosmic_byte_blitz_app\resources\app.asar.bak"),
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\cosmic_byte_blitz_app\resources\app.asar"),
]


def find_base_asar(cli_arg=None):
    if cli_arg and os.path.exists(cli_arg):
        return cli_arg
    for p in DEFAULT_BASE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "Could not locate base app.asar(.bak) for node_modules. "
        "Pass path as argument or place stock app.asar in vendor/app.asar."
    )


def add_app_files_to_manifest(manifest_root, rel_parts, file_bytes_map, cur_dir):
    for entry in sorted(os.listdir(cur_dir)):
        if entry.endswith(".orig") or entry == "node_modules":
            continue
        full = os.path.join(cur_dir, entry)
        parts = rel_parts + [entry]
        rel_key = "/".join(parts)
        if os.path.isdir(full):
            node = manifest_root["files"].setdefault(entry, {"files": {}})
            add_app_files_to_manifest(node, parts, file_bytes_map, full)
        else:
            with open(full, "rb") as f:
                file_bytes_map[rel_key] = f.read()
            manifest_root["files"][entry] = {"size": len(file_bytes_map[rel_key]), "offset": "0"}


def main():
    base_asar = find_base_asar(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"Using base ASAR for node_modules: {base_asar}")

    with open(base_asar, "rb") as f:
        _, u1, _, json_len = struct.unpack("<IIII", f.read(16))
        base_offset = 8 + u1
        manifest = json.loads(f.read(json_len).decode("utf-8"))

        # Read packed node_modules bytes from base ASAR
        packed_nm = {}

        def read_nm(node, rel_parts):
            if "files" in node:
                for k, v in node["files"].items():
                    read_nm(v, rel_parts + [k])
            elif not node.get("unpacked"):
                f.seek(base_offset + int(node["offset"]))
                packed_nm["/".join(rel_parts)] = f.read(int(node["size"]))

        if "node_modules" in manifest["files"]:
            read_nm(manifest["files"]["node_modules"], ["node_modules"])

    app_bytes = {}
    add_app_files_to_manifest(manifest, [], app_bytes, APP_DIR)

    blobs = []
    cur_offset = 0

    def assign_offsets(node, rel_parts):
        nonlocal cur_offset
        if "files" in node:
            for k in list(node["files"].keys()):
                assign_offsets(node["files"][k], rel_parts + [k])
        elif not node.get("unpacked"):
            key = "/".join(rel_parts)
            data = app_bytes.get(key)
            if data is None:
                data = packed_nm.get(key)
            if data is None:
                raise RuntimeError(f"Missing file bytes for ASAR entry: {key}")
            node["size"] = len(data)
            node["offset"] = str(cur_offset)
            blobs.append(data)
            cur_offset += len(data)

    assign_offsets(manifest, [])

    os.makedirs(BUILD_DIR, exist_ok=True)
    json_bytes = json.dumps(manifest, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    jlen = len(json_bytes)
    aligned_jlen = (jlen + 3) & ~3
    pad = b"\x00" * (aligned_jlen - jlen)
    u2 = 4 + aligned_jlen
    u1 = u2 + 4

    with open(OUT_ASAR, "wb") as out:
        out.write(struct.pack("<IIII", 4, u1, u2, jlen))
        out.write(json_bytes)
        out.write(pad)
        for b in blobs:
            out.write(b)

    print(f"Built {OUT_ASAR} ({os.path.getsize(OUT_ASAR)} bytes, {len(blobs)} packed files)")


if __name__ == "__main__":
    main()
