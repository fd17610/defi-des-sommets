# image fixe de fin de plongee (t = 10,6 s du film), pour un zoom lent et sans tremblement sous le texte
import film,cv2,sys,os
from PIL import Image
os.makedirs('fin',exist_ok=True)
for n in (map(int,sys.argv[1].split(',')) if len(sys.argv)>1 else range(1,15)):
    for z in film.images(n,[318/film.FPS]): Image.fromarray(cv2.GaussianBlur(z[...,:3],(0,0),.55)[...,::-1]).save(f'fin/{n}.webp',quality=90,method=6)
