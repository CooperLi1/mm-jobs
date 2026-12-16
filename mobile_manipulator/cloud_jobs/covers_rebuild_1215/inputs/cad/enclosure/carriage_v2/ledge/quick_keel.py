import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sleeve2 as S
k, wl, wr = S.hull('B') if hasattr(S,'hull') else None
print('KEEL vol', round(k.val().Volume(),1), 'valid', k.val().isValid(), 'WING vol', round(wl.val().Volume(),1), wl.val().isValid())
b = S.band_half(); print('BAND vol', round(b.val().Volume(),1), b.val().isValid())
