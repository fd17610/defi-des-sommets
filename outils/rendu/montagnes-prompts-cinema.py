# Kit « lumière de cinéma » : à lancer depuis le dossier de sortie
import os,html,zipfile
from PIL import Image
src=open('/home/claude/defi/pack/kit.py',encoding='utf-8').read().split('OR=[')[0];exec(src)
VUES='/home/claude/defi-des-sommets/visuel/m/';REL='/home/claude/defi/pack/'
LUM='Cinematic light: the sun is very low on the left, almost grazing the mountain. The ridges and faces turned to the sun glow in warm gold, the opposite faces fall into deep blue shadow that still shows detail, every ridge casts a long shadow, strong contrast. A slight atmospheric haze separates the successive ridges and gives a feeling of immense size. A little thin mist lies only at the bottom of the valleys and never touches the mountain outline.'
def suite(n,neige):
    s=' The snow is warm golden in the sun and blue in the shade, never pink, with a clean edge against the magenta.' if neige else ''
    l=' No glowing lava, no fire, no smoke.' if n in(1,2,4,5) else ''
    return f'{LUM}{s} Look of a premium documentary film, professional landscape photography, extremely sharp and detailed everywhere. The sky must be a plain solid magenta background (#FF00FF), exactly along the mountain outline, with no glow and no sun visible.{l} No clouds in the sky, no people, no path, no text. 16:9, highest resolution.'
FAIT=[(1,'Montagne Pelee','Montagne Pelée',0),(2,'La Soufriere','La Soufrière',0),(4,'Piton des Neiges','Piton des Neiges',0),(5,'Etna','Etna',1),(6,'Mont Fuji','Mont Fuji',1),(7,'Mauna Kea','Mauna Kea',1)]
def relum(n,neige):
    m='same mountain, same silhouette, same ridges, same valleys, same rocks and vegetation, same camera angle, same framing. Do not move, add or remove any relief. '
    a='Keep this exact photograph: '+m+'Change only the light. '+suite(n,neige)
    b='Keep the first image exactly: '+m+'Change only the light, so that it matches the light and the colors of the second image. '+suite(n,neige)
    # la vue 3 du Fuji et de la Soufrière a des bandes étirées au bord : on les fait remplacer
    c=b.replace('Change only the light, so','The first image has stretched, striped bands along its left and bottom edges: replace only these bands with the natural slope continuing. Otherwise change only the light, so') if n in(2,6) else b
    return a,b,c
def neuf(m):
    n,_,_,d,a,b,c=m
    p1=f"Turn this 3D terrain render into a real photograph of the same mountain: {d}, seen from a drone. {GARDE.format(r='reference')} Only replace the surfaces with real ones: {a}. {ech(n)} {suite(n,1)}"
    g="The first image is a 3D terrain render. The second image is the photographic style to match: same light, same colors, same materials. "
    p2=g+f"Turn the first image into a real photograph of the same mountain, {d}, seen closer from a drone. {GARDE.format(r='first')} Only replace the surfaces with real ones: {b.replace('the reference','the first image')}. {ech(n)} {suite(n,1)}"
    p3=g+f"Turn the first image into a real photograph of the summit of the same mountain, {d}, seen from a drone. {GARDE.format(r='first')} Only replace the surfaces with real ones: {c.replace('the reference','the first image')}. {ech(n)} {suite(n,1)}"
    return p1,p2,p3
D={m[0]:m for m in M};L=[(n,D[n][1],D[n][2],neuf(D[n]),REL,'.png') for n in(14,13,12,11,10,9,8,3)]+[(n,a,b,relum(n,s),VUES,'.webp') for n,a,b,s in FAIT]
N=[('1-ensemble',0,"Vue d'ensemble"),('2-bas',2,'Le bas de la montée'),('3-haut',1,'Le haut et le sommet')]
corps='';som=''
for n,dn,nom,P,dos0,ext in L:
    dos=f'{n:02d} {dn}';os.makedirs(dos,exist_ok=True);os.makedirs('apercus',exist_ok=True);txt=''
    som+=f'<a href="#m{n}" data-m="{n}">{html.escape(nom)}</a>';corps+=f'<section id="m{n}"><h2>{html.escape(nom)}</h2>'
    for i,(f,k,t) in enumerate(N):
        im=Image.open(f'{dos0}{n}-{k}{ext}').convert('RGBA');fd=Image.new('RGBA',im.size,(255,0,255,255));fd.alpha_composite(im);im=fd.convert('RGB')
        im.save(f'{dos}/{f}.jpg',quality=95,subsampling=0);im.resize((640,360)).save(f'apercus/{n}-{i+1}.jpg',quality=80)
        jo=f'<b>{f}.jpg</b>'+('' if i==0 else " puis ton résultat de la vue d'ensemble")
        corps+=f'<article><img src="apercus/{n}-{i+1}.jpg" alt="{html.escape(t)}"><div><h3>{i+1}. {t}</h3><p>À joindre : {jo}, dans le dossier « {dos} »</p><textarea readonly>{html.escape(P[i])}</textarea><div class="b"><button data-c>Copier le prompt</button><label><input type="checkbox" data-f="{n}-{i+1}"> Fait</label></div></div></article>'
        txt+=f'{i+1}. {t}\r\nÀ joindre : {f}.jpg'+('' if i==0 else " puis ton résultat de la vue d'ensemble")+f'\r\n\r\n{P[i]}\r\n\r\n\r\n'
    corps+='</section>';open(f'{dos}/prompts.txt','w',encoding='utf-8-sig',newline='').write(txt)
gab=open('/home/claude/defi/pack/kit.py',encoding='utf-8').read();a=gab.index("write('''<!DOCTYPE")+9;b=gab.index("</html>''')")+7
h=gab[a:b];i=h.index('<main>')+6;j=h.index('<nav>',i)
h=h[:i]+"<h1>Lumière de cinéma : 14 montagnes, 42 images</h1><ol><li>Commence par l'Everest et envoie ses 3 images à Claude, pour comparer sur le site avant de faire les autres.</li><li>Format 16:9, la plus haute résolution possible, sans recadrer.</li><li>Pour chaque montagne, commence par la vue d'ensemble : les deux autres images s'en servent comme modèle.</li><li>Compare le contour avec l'image de départ. Si les crêtes ont bougé, relance.</li></ol>"+h[j:]
h=h.replace("<nav>'''+som+'</nav>'+corps+'''</main>",'<nav>'+som+'</nav>'+corps+'</main>').replace("'sommet-'","'cinema-'")
assert "'''" not in h
open('OUVRE-MOI.html','w',encoding='utf-8').write(h)
z=zipfile.ZipFile('../prompts-lumiere-cinema.zip','w',zipfile.ZIP_DEFLATED)
for r,_,F in os.walk('.'):
    for f in F: q=os.path.join(r,f);z.write(q,os.path.relpath(q,'.'))
z.close()
