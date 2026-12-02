#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
python3 src/make_assets.py
(cd build && i686-w64-mingw32-windres assets.rc -O coff -o assets.o)
i686-w64-mingw32-gcc -std=c11 -O2 -Wall -Wextra -Wno-unused-parameter -DUNICODE -D_UNICODE -mwindows -static -march=i686 -Wl,--major-os-version,6,--minor-os-version,1,--major-subsystem-version,6,--minor-subsystem-version,1 src/littlekeys.c build/assets.o -o build/LittleKeys.exe -lgdi32 -luser32 -lwinmm
python3 - <<'PY'
from pathlib import Path
import struct
b=Path('build/LittleKeys.exe').read_bytes()
p=struct.unpack_from('<I',b,60)[0]
assert b[p:p+6]==b'PE\x00\x00L\x01'
assert struct.unpack_from('<H',b,p+24)[0]==0x10b
assert struct.unpack_from('<HH',b,p+24+48)==(6,1)
assert len(b)<96*1024*1024
print('PE32 x86, subsystem 6.1, size',len(b))
PY
