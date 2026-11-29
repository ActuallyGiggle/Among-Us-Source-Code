# Among Us — Decompiled Source & Extracted Dump

Unofficial extraction and dump from **Among Us** (locally owned copy).  
This repository contains IL2CPP dump outputs, decompiled/reconstructed code files, and helper scripts for analysis. It is not an official source release and is not affiliated with, endorsed by, or supported by **Innersloth LLC**.

## Contents
- `DecompiledCode/dump.cs` — decompiled/dumped C# type and method definitions
- `Il2CppDumper/` — IL2CPP dumper binaries, configuration, and scripts (`config.json`, Ghidra/IDA scripts)
- `Il2CppOutput/dump.cs` and `Il2CppOutput/il2cpp.h` — IL2CPP metadata dump and C/C++ header definitions (plus any generated dump files)
- `Tools/extract_all.py` and `Tools/summarize_dump.py` — helper scripts for parsing and summarizing dump data
- `README.md` — repository overview and notice

## Credits
**Among Us** is developed and published by **Innersloth LLC**.  
Official website: https://www.innersloth.com/  
Game page: https://www.innersloth.com/games/among-us/

Among Us® and related marks are property of **Innersloth LLC**. All rights reserved.

Extraction and analysis tools used:
- **Il2CppDumper** — Unity IL2CPP metadata dumping and script generation
- **Python (`Tools/`)** — dump parsing and summarization utilities

## Legal Notice
No license is granted by this repository. All game code, structures, assets, and intellectual property remain the property of their respective rights holders (**Innersloth LLC** and third parties). This content is provided only for personal, educational study of how the game works. Do not redistribute proprietary game assets, use them in your own projects without rights, or claim authorship of the original work.

If you enjoy the game, please support the original developer by purchasing it from official storefronts.

## Notes
- Dumped and decompiled outputs generated from compiled IL2CPP binaries may not compile as-is, can omit or alter inlined/generic structures, and may contain compiler-generated names or artifacts.
- Large raw game files (`RawGame/`) are excluded via `.gitignore`.
