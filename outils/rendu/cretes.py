# ligne de crete autour de chaque cime (vue rapprochee N-1), pour planter le drapeau et poser les grimpeurs. A relancer apres chaque nouvelle montagne.
import json,re,numpy as np
from PIL import Image
S=open('visuel/sentiers.js').read();P=json.JSONDecoder().raw_decode(S[S.index('var SENTIERS=')+13:])[0];C={}
for n in range(1,15):
    a=np.asarray(Image.open(f'visuel/m/{n}-1.webp').convert('RGBA'))[...,3]>128;h,w=a.shape;t=np.where(a.any(0),a.argmax(0),h).astype(float);x=int(P[f'{n}-1'][-1][0]*w)
    X=np.clip(np.arange(x-720,x+721,20),4,w-5);C[n]=[round((x-720)/w,5),round(20/w,6),[round(float(np.median(t[i-4:i+5]))/h,4) for i in X]]
S=re.sub(r'\nvar CRETES=.*','',S.rstrip());open('visuel/sentiers.js','w').write(S+'\nvar CRETES='+json.dumps(C,separators=(',',':'))+';\n')
