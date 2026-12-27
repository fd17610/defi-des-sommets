# sentiers retraces depuis le bas de l'image (sentiers-du-bas.c) : usage python3 sentiers-du-bas.py dossier_des_path 3 8 9 13 14
# altitude affichee : 30 % vrai denivele, 70 % longueur a l'ecran, pour que l'avancee se voie du bas jusqu'en haut
import json,sys,numpy as np
F='visuel/sentiers.js';S=open(F).read();i=S.index('var SENTIERS=')+13;J,n=json.JSONDecoder().raw_decode(S[i:])
for s in sys.argv[2:]:
    P=[np.array([list(map(float,l.split())) for l in open(f'{sys.argv[1]}/path{s}_{c}.txt')]) for c in(0,1,2)];h=P[0][:,2];top=J[f'{s}-0'][-1][2]
    d=np.maximum(np.diff(h),0);l=np.hypot(np.diff(P[0][:,0])*2400,np.diff(P[0][:,1])*1350);a=np.r_[0,np.cumsum(.3*d/d.sum()+.7*l/l.sum())];a=h[0]+(top-h[0])*a
    for c in(0,1,2):
        L=[[round(p[0],4),round(p[1],4),round(z,1)] for p,z in zip(P[c],a) if p[0]>-8];L[-1]=J[f'{s}-{c}'][-1][:2]+[round(a[-1],1)];J[f'{s}-{c}']=L
    print(s,len(L),round(h[0]),top)
open(F,'w').write(S[:i]+json.dumps(J,separators=(',',':'))+S[i+n:])
