import json
import os
import re
from collections import Counter
from pathlib import Path

TARGET = Path(os.environ.get("AMONGUS_EXTRACT_ROOT", Path(__file__).resolve().parents[1]))
DUMP = TARGET / "Il2CppOutput" / "dump.cs"
OUT = TARGET / "Reports" / "il2cpp_summary.json"

TYPE_RE = re.compile(r"\b(public|private|internal|protected)?\s*(sealed\s+|abstract\s+|static\s+)*(class|struct|enum|interface)\s+([A-Za-z_][A-Za-z0-9_]*)")


def main():
    text = DUMP.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    assemblies = [ln for ln in lines if ln.startswith("// Image ")]
    type_kinds = Counter()
    type_names = []
    for ln in lines:
        m = TYPE_RE.search(ln)
        if m:
            kind = m.group(3)
            name = m.group(4)
            type_kinds[kind] += 1
            type_names.append(name)

    method_entries = [ln for ln in lines if "RVA:" in ln]
    field_entries = [ln for ln in lines if re.search(r"\bpublic\s+[A-Za-z_][\w<>,.\[\]]*\s+[A-Za-z_]\w*\s*;", ln)]

    summary = {
        "dump_file": str(DUMP.relative_to(TARGET)).replace("\\", "/"),
        "lines": len(lines),
        "bytes": DUMP.stat().st_size,
        "assemblies": len(assemblies),
        "types": dict(type_kinds),
        "type_count": sum(type_kinds.values()),
        "method_entries_approx": len(method_entries),
        "public_field_entries_approx": len(field_entries),
        "sample_type_names": type_names[:50],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
