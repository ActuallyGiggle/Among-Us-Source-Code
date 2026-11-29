# Among Us — extracted data and IL2CPP dump

Extracted from a locally installed Steam copy of **Among Us** (Windows).

## Repository layout

| Path | Description |
|---|---|
| `RawGame/` | Byte-for-byte copy of the installed game, including `Among Us_Data/` |
| `Il2CppOutput/` | Il2CppDumper v6.7.46 output: `dump.cs`, `il2cpp.h`, `script.json`, `stringliteral.json`, Ghidra/IDA scripts, and `DummyDll/` |
| `DecompiledCode/dump.cs` | Copy of the IL2CPP C# signature dump for browsing or importing into an IDE |
| `ExtractedAssets/` | UnityPy asset export: PNG textures/sprites, WAV/raw audio, shaders, text assets, meshes, fonts, and JSON/binary dumps for other object types |
| `Reports/asset_extraction_report.json` | Per-file object counts, export counts, and errors from the asset pass |
| `Reports/il2cpp_summary.json` | Summary of assemblies, types, fields, and method entries in `dump.cs` |
| `Tools/extract_all.py` | Custom UnityPy exporter used for the asset pass |
| `Tools/summarize_dump.py` | Generates `Reports/il2cpp_summary.json` |
| `Il2CppDumper/` | Il2CppDumper executable and config used for the code dump |

## Key numbers

| Metric | Value |
|---|---:|
| Raw game files | 105 (~1.07 GB) |
| Unity objects scanned | 299,396 |
| Objects exported | 259,974 |
| Asset export errors | 0 |
| Extracted asset files | 264,408 (~2.35 GB) |
| IL2CPP assemblies | 92 |
| Types found | 18,664 |
| Approx. method entries | 174,822 |
| Total repository size | ~3.65 GB |

## About the code dump

Among Us ships as an **IL2CPP** Unity build. The original C# source is compiled into native machine code in `GameAssembly.dll`; it is not present in the install.

- `dump.cs` and `DummyDll/` contain signatures, offsets, attributes, type hierarchies, and string literals.
- Method bodies in the dummy assemblies are stubs, not working game logic.
- `il2cpp.h` together with `ghidra.py` / `ida.py` can be used in Ghidra or IDA to map native functions back to managed method names and inspect the compiled implementation.

## Re-running the scripts

Both scripts resolve the repository root from their own location, so they work from any checkout.

```powershell
python Tools/extract_all.py
python Tools/summarize_dump.py
```

Requirements:

- Python 3.12
- `UnityPy==1.25.4`
- A populated `RawGame/Among Us_Data/` directory

The IL2CPP dump was produced with Il2CppDumper v6.7.46 using `GameAssembly.dll` and `il2cpp_data/Metadata/global-metadata.dat`.

### Asset export notes

UnityPy 1.25.4 has a broken `GameObject` exporter for this game build, so `GameObject` objects are skipped. All other supported types are exported with appropriate extensions. Objects without a dedicated UnityPy exporter are serialized to JSON, with a raw-byte fallback. Files UnityPy cannot parse are copied unchanged into `ExtractedAssets/_RawFiles/`.

## Large files and Git LFS

Three files exceed GitHub’s 100 MB per-file limit and are tracked through `.gitattributes` with Git LFS:

- `RawGame/Among Us_Data/sharedassets2.assets.resS`
- `RawGame/Among Us_Data/StreamingAssets/aa/Steam/StandaloneWindows/initialcosmetics_assets_all.bundle`
- `RawGame/Among Us_Data/StreamingAssets/aa/Steam/StandaloneWindows/initialmaps_assets_all.bundle`

Install Git LFS before adding or cloning:

```powershell
git lfs install
git lfs pull
```

If these files were already committed without LFS, migrate them with `git lfs migrate import --include="..."` before pushing.
