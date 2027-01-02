# guia.py <pasta>: troca cada EXR de guia por um .npz pequeno: z (metros, de frente para a lente), vai e vem (pixels até o quadro seguinte e o anterior, y para baixo), quem
import glob, os, sys
import numpy as np, OpenEXR
for p in sorted(glob.glob(sys.argv[1] + '/*.exr')):
    with OpenEXR.File(p, separate_channels=True) as e: c = {k.split('.', 1)[1]: np.array(v.pixels) for k, v in e.channels().items()}
    z = next(v for k, v in c.items() if k.startswith('Depth')); X, Y, Z, W = (c.get('Vector.' + k, np.zeros_like(z)) for k in 'XYZW'); q = next((v for k, v in c.items() if k.startswith('IndexOB')), np.zeros_like(z))
    np.savez_compressed(p[:-4] + '.npz', z=z.astype(np.float32), vem=np.stack([X, -Y], -1).astype(np.float32), vai=np.stack([-Z, W], -1).astype(np.float32), quem=q.astype(np.uint8)); os.remove(p)
print('GUIA', len(glob.glob(sys.argv[1] + '/*.npz')), 'quadros', z.shape, sorted(c))
