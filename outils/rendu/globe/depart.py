# premiere image de chaque film : affichee tout de suite, pendant que la video se charge
import film
from PIL import Image
for n in range(1,15):
    for z in film.images(n,[0.]): Image.fromarray(z[...,:3][...,::-1]).save(f'fin/{n}-d.webp',quality=82,method=6)
