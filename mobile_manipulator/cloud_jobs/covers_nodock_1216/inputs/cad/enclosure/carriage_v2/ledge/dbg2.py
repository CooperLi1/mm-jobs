import os, sys, numpy as np
sys.argv = ['x', 'dbg']; os.environ['WHAT'] = 'none'
exec(open('ledge/look1.py').read())
out, per = sweep(n=12)
print(len(per), [len(p['seen']) for p in per], out[:3])
