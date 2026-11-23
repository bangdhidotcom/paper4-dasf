#!/usr/bin/env bash
set -u
RESEARCH_DIR=${RESEARCH_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}
export MATRIX_DIR=${MATRIX_DIR:-$HOME/matrix4}
mkdir -p "$MATRIX_DIR"
python3 - <<'PY'
import os
protos = ['DBR','EEDBR','VBF','DASF']
dens = ['SPARSE','MEDIUM','DENSE']
voids = ['NO_VOID','SMALL_VOID','LARGE_VOID']
matrix_dir = os.environ.get('MATRIX_DIR', '/home/xsar/matrix4')
with open(os.path.join(matrix_dir, 'manifest.txt'), 'w') as f:
    for d in dens:
        for v in voids:
            for p in protos:
                for s in range(1, 31):
                    f.write(f'{p} {d} {v} {s}\n')
print('manifest lines:', len(protos)*len(dens)*len(voids)*30)
PY
xargs -P4 -n4 bash "$RESEARCH_DIR/run_one4.sh" < "$MATRIX_DIR/manifest.txt"
echo MATRIX_DONE
