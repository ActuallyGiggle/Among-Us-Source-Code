import json
import os
import re
import shutil
import traceback
from collections import Counter
from pathlib import Path

import UnityPy
from UnityPy.tools.extractor import EXPORT_TYPES, export_obj

TARGET = Path(os.environ.get("AMONGUS_EXTRACT_ROOT", Path(__file__).resolve().parents[1]))
DATA_DIR = TARGET / "RawGame" / "Among Us_Data"
OUT_DIR = TARGET / "ExtractedAssets"
REPORT_PATH = TARGET / "Reports" / "asset_extraction_report.json"

# Types with a known-good dedicated exporter and a preferred extension.
EXT_BY_TYPE = {
    "Texture2D": ".png",
    "Sprite": ".png",
    "TextAsset": ".txt",
    "Shader": ".txt",
    "Mesh": ".obj",
    "AudioClip": "",       # exporter creates .wav itself
    "Font": "",            # exporter creates .ttf/.otf itself
    "MonoBehaviour": "",   # exporter creates .json/.bin itself
}

# exportGameObject in UnityPy 1.25.4 is broken for this build (missing m_PathID).
SKIP_TYPES = {"GameObject"}


def safe_name(value: str, fallback: str) -> str:
    value = (value or "").strip() or fallback
    value = re.sub(r"[^\w\-. ]+", "_", value, flags=re.UNICODE)
    value = value.strip(" .")[:120]
    return value or fallback


def json_default(value):
    if isinstance(value, (bytes, bytearray)):
        return {"__bytes__": bytes(value).hex()}
    return str(value)


def export_unknown(obj, dest_dir: Path, name: str):
    """Serialize an object type UnityPy has no dedicated exporter for."""
    try:
        data = obj.parse_as_dict()
        payload = json.dumps(data, indent=2, ensure_ascii=False, default=json_default).encode("utf-8")
        ext = ".json"
    except Exception:
        try:
            payload = bytes(obj.get_raw_data())
            ext = ".bin"
        except Exception:
            payload = f"// UnityPy could not decode object {obj.path_id} ({obj.type.name})\n".encode("utf-8")
            ext = ".txt"

    out = dest_dir / f"{name}_{obj.path_id}{ext}"
    out.write_bytes(payload)
    return [(obj.assets_file, obj.path_id)]


def export_audio_raw(obj, dest_dir: Path, name: str):
    """Fallback for AudioClips that FMOD cannot decode into WAV."""
    clip = obj.read()
    payload = bytes(clip.m_AudioData) if clip.m_AudioData else bytes(obj.get_raw_data())
    out = dest_dir / f"{name}_{obj.path_id}.rawaudio"
    out.write_bytes(payload)
    return [(obj.assets_file, obj.path_id)]


def export_one_file(src: Path, dest_root: Path):
    env = UnityPy.load(str(src))
    counts = Counter()
    exported = 0
    errors = []

    for obj in env.objects:
        type_name = obj.type.name
        counts[type_name] += 1
        if type_name in SKIP_TYPES:
            continue

        try:
            try:
                instance = obj.parse_as_object()
                name = getattr(instance, "m_Name", type_name)
            except Exception:
                name = type_name
            name = safe_name(str(name), type_name)
            type_dir = dest_root / safe_name(type_name, "Object")
            type_dir.mkdir(parents=True, exist_ok=True)

            if obj.type in EXPORT_TYPES:
                fp = str(type_dir / name)
                ext = EXT_BY_TYPE.get(type_name, "")
                if ext:
                    fp += ext
                try:
                    result = export_obj(
                        obj,
                        fp,
                        append_path_id=True,
                        export_unknown_as_typetree=False,
                    )
                except Exception:
                    if type_name == "AudioClip":
                        result = export_audio_raw(obj, type_dir, name)
                    else:
                        result = export_unknown(obj, type_dir, name)
            else:
                result = export_unknown(obj, type_dir, name)
            if result:
                exported += 1
        except Exception as exc:
            errors.append({
                "path_id": getattr(obj, "path_id", None),
                "type": type_name,
                "error": repr(exc),
            })

    return counts, exported, errors


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "_RawFiles").mkdir(parents=True, exist_ok=True)

    report = {
        "source": str(DATA_DIR.relative_to(TARGET)).replace("\\", "/"),
        "output": str(OUT_DIR.relative_to(TARGET)).replace("\\", "/"),
        "files": [],
        "copied_non_unity_files": [],
        "totals": {"objects": 0, "exported": 0, "errors": 0},
    }

    all_files = sorted(p for p in DATA_DIR.rglob("*") if p.is_file())
    for src in all_files:
        rel = src.relative_to(DATA_DIR)
        stem = safe_name("-".join(rel.with_suffix("").parts), src.stem or "file")
        dest_root = OUT_DIR / stem

        try:
            counts, exported, errors = export_one_file(src, dest_root)
            report["files"].append({
                "file": str(rel).replace("\\", "/"),
                "unity_file": True,
                "object_counts": dict(counts),
                "exported_objects": exported,
                "errors": errors,
                "bytes": src.stat().st_size,
            })
            report["totals"]["objects"] += sum(counts.values())
            report["totals"]["exported"] += exported
            report["totals"]["errors"] += len(errors)
            print(f"OK   {rel} objects={sum(counts.values())} exported={exported} errors={len(errors)}")
        except Exception as exc:
            # Not a Unity serialized file: preserve the original bytes as-is.
            raw_dest = OUT_DIR / "_RawFiles" / rel
            raw_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, raw_dest)
            report["copied_non_unity_files"].append(str(rel).replace("\\", "/"))
            report["files"].append({
                "file": str(rel).replace("\\", "/"),
                "unity_file": False,
                "reason": repr(exc),
                "bytes": src.stat().st_size,
            })
            print(f"COPY {rel} ({type(exc).__name__})")

    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("TOTALS", json.dumps(report["totals"]))
    print("REPORT", REPORT_PATH)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
