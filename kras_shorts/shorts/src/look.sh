#!/bin/bash
# look.sh n t1 t2 ... : composited preview stills of Short n on one sheet -> $LF_WORK/v/sheet<n>.png
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); n=$1; shift
python3 $([ -f skit$n.py ] && echo skit.py || echo base.py) "$n" still "$@" && node still.js "$n" "$@" && python3 - "$n" "$@" <<'EOF'
import os, sys
from PIL import Image
n, *ts = sys.argv[1:]; O = f"{os.environ['LF_WORK']}/v"; I = [Image.open(f'{O}/{n}/ov_{float(t):05.2f}.jpg').resize((450, 800), Image.LANCZOS) for t in ts]
c = 5; S = Image.new('RGB', (c * 456, -(-len(I) // c) * 806), 'white'); [S.paste(im, (i % c * 456, i // c * 806)) for i, im in enumerate(I)]; S.save(f'{O}/sheet{n}.png')
EOF
