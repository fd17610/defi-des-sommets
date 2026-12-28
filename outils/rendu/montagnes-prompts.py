import os,html,json,zipfile
from PIL import Image
M=[
(2,'La Soufriere','La Soufrière','La Soufrière, Guadeloupe, a 1467 m tropical volcano with a rocky lava dome',
 'dense dark green rainforest on all the slopes, low moss and wet grass near the summit, bare grey and brown rock on the lava dome, a few small fields and villages at the bottom',
 'dense tropical rainforest with fine tree canopy, tree ferns, exposed dark volcanic rock on the steep walls, a few small fields at the bottom',
 'moss, short yellow-green grass and low shrubs, bare grey andesite rock and deep cracks on the summit dome, pale sulphur stains on the rock, denser forest lower down'),
(3,'Kosciuszko','Kosciuszko','Mount Kosciuszko, Snowy Mountains, Australia, a 2228 m rounded mountain',
 'rounded golden alpine grassland on the upper plateau with scattered granite boulders, grey-green eucalyptus and snow gum forest on the steep lower slopes and in the ravines',
 'golden alpine grass and heath on the upper slopes, scattered granite boulders, grey-green snow gum forest on the lower slopes',
 'golden and olive alpine grass tussocks, heath, clusters of large grey granite boulders, a few small old snow patches'),
(4,'Piton de la Fournaise','Piton de la Fournaise','Piton de la Fournaise, Réunion island, a 2632 m basalt shield volcano',
 'dark grey and black basalt with old solidified lava flows on the summit cone and on the caldera floor, high vertical dark cliffs around the caldera, green and olive heath and shrubs on the lower outer slopes. Ignore the red tint of the reference: the rock must be dark grey, black and brown',
 'dark grey and black basalt, old solidified lava flows with rough and ropy textures, brown cinder, high vertical cliffs in the background, sparse green shrubs at the bottom. Ignore the red tint of the reference: the rock must be dark grey, black and brown',
 'black and dark grey basalt, rough solidified lava flows, brown and rust cinder near the crater rim, layered crater walls. Ignore the red tint of the reference: the rock must be dark grey, black and brown'),
(5,'Etna','Etna','Mount Etna, Sicily, a 3400 m active volcano',
 'black volcanic ash and dark solidified lava flows on the upper slopes, fresh white snow on the summit cone exactly where it is white in the reference, pine and chestnut forest patches, old grey lava fields and small villages lower down',
 'black ash, dark rough solidified lava flows, old grey lava fields, small extinct craters, patches of pine forest, white snow on the summit cone exactly where it is white in the reference',
 'black volcanic ash and cinder, dark rough solidified lava flows, white snow with natural wind texture on the cone exactly where it is white in the reference'),
(6,'Mont Fuji','Mont Fuji','Mount Fuji, Japan, a 3776 m symmetrical volcano',
 'pure white snow on the summit cone exactly where it is white in the reference, dark red and brown volcanic scree below the snow, dense green forest lower down, a vast forest plain at the base',
 'white snow on the summit cone exactly where it is white in the reference, dark red and brown volcanic scree with erosion gullies, green larch and conifer forest at the bottom',
 'white snow with natural wind texture running down the gullies exactly where it is white in the reference, dark red and brown volcanic scree and rock, sparse green vegetation at the bottom'),
(7,'Mauna Kea','Mauna Kea','Mauna Kea, Hawaii, a 4207 m shield volcano',
 'red, rust and brown cinder on the upper slopes, many small rounded cinder cones, a little white snow on the summit exactly where it is white in the reference, dry yellow grassland and green shrubs lower down, dark old lava at the base',
 'red, rust and brown volcanic cinder, many small rounded cinder cones, dark old lava, dry yellow grass at the bottom, a little white snow on the summit exactly where it is white in the reference',
 'red, rust and brown fine cinder, smooth cinder cones, dark rock, patches of white snow exactly where it is white in the reference. No buildings, no telescopes'),
(8,'Mont Blanc','Mont Blanc','Mont Blanc, French Alps, 4806 m, with its snow dome and its glaciers',
 'white snow and glaciers with crevasses on the upper part exactly where it is white in the reference, grey and brown granite cliffs, green alpine meadows, dark conifer forest on the lower slopes',
 'white snow and glaciers with crevasses and seracs exactly where it is white in the reference, grey and brown granite walls, moraines, alpine meadows and dark conifer forest lower down',
 'white snow with natural wind texture, glaciers with crevasses and seracs, grey and brown granite walls exactly where rock is visible in the reference'),
(9,'Vinson','Vinson','Mount Vinson, Antarctica, a remote 4892 m polar massif with a sharp rocky summit pyramid, a snow saddle and a long wall of rock buttresses above a huge glacier',
 'rough dark brown and grey rock on the buttresses, ribs and cliffs exactly where rock is visible in the reference, narrow snow gullies between the ribs, wind-packed Antarctic snow, a wide smooth glacier in the foreground with fine crevasses and small seracs, blue ice in the shadows',
 'wide glacier with fine crevasses and small seracs, wind-carved snow, rough dark brown and grey rock on the buttresses and cliffs exactly where rock is visible in the reference, narrow snow gullies, blue ice in the shadows',
 'shattered dark brown and grey rock on the summit pyramid, ribs and cliffs exactly where rock is visible in the reference, narrow snow gullies, wind-packed snow, blue ice in the shadows'),
(10,'Elbrouz','Elbrouz','Mount Elbrus, Caucasus, Russia, a 5642 m volcano with two rounded summits covered with ice',
 'white snow and thick glaciers with crevasses on the two summits, dark brown volcanic rock and moraines below the ice, dry alpine grass and rocky ridges in the foreground',
 'white snow and thick glaciers with crevasses, dark brown volcanic rock and moraines, dry alpine grass at the bottom left',
 'white snow with natural wind texture, blue ice and crevasses in the shadows, a few dark rocks'),
(11,'Kilimandjaro','Kilimandjaro','Mount Kilimanjaro, Tanzania, a 5895 m volcano with a flat summit',
 'white glacier ice and snow on the flat summit exactly where it is white in the reference, brown and grey volcanic scree, wide golden-brown alpine desert, moorland, then dense green rainforest at the base',
 'white glacier ice and snow on the summit exactly where it is white in the reference, brown and grey volcanic scree, golden-brown alpine desert and moorland with giant groundsels too small to be noticed, dense green forest at the bottom',
 'white glacier ice with vertical ice walls and snow exactly where it is white in the reference, brown and grey volcanic scree and rock, erosion gullies'),
(12,'Denali','Denali','Denali, Alaska, a 6190 m massive mountain covered with ice',
 'white snow, huge glaciers with crevasses, hanging seracs, blue ice in the shadows, dark granite walls exactly where rock is visible in the reference',
 'white snow, glaciers with crevasses, hanging seracs, blue ice in the shadows, dark granite walls exactly where rock is visible in the reference',
 'white snow with natural wind texture, seracs, crevasses, blue ice, dark granite outcrops exactly where rock is visible in the reference'),
(13,'Aconcagua','Aconcagua','Aconcagua, Andes, Argentina, a 6961 m dry rocky mountain',
 'red, ochre and brown bare rock with visible geological layers, large scree slopes, white snow and glaciers exactly where it is white in the reference, no vegetation',
 'red, ochre and brown bare rock with visible geological layers, large scree slopes, white snow and glaciers exactly where it is white in the reference, no vegetation',
 'ochre, brown and dark grey bare rock with visible layers, scree, white snow and ice exactly where it is white in the reference'),
(14,'Everest','Everest','the north face of Mount Everest, Himalaya, 8849 m, seen from Tibet',
 'dark grey and brown layered rock with the pale yellow rock band near the summit, white snow and ice exactly where it is white in the reference, large glaciers with crevasses and moraines in the foreground',
 'dark grey and brown layered rock with the pale yellow rock band near the summit, white snow and ice exactly where it is white in the reference, glaciers with crevasses and moraines',
 'dark grey and brown layered rock with the pale yellow rock band near the summit, wind-blown white snow and ice exactly where it is white in the reference'),
]
VOLC={2,4,5,6,7,10,11}
def fin(n):
    lave=' No glowing lava, no fire, no smoke.' if n in(2,4,5) else ''
    neige=' Keep a clean edge between the snow and the magenta background, with no pink reflection on the snow.' if n in(5,6,7,8,9,10,11,12,13,14) else ''
    return f'Low golden evening light from the left, deep shadows, natural colors, professional landscape photography, extremely sharp and detailed everywhere. Replace the sky with a plain solid magenta background (#FF00FF), exactly along the mountain outline.{neige}{lave} No clouds, no fog, no people, no path, no text.'
GARDE='Keep exactly the same silhouette, the same ridges, the same valleys, the same camera angle and the same framing as the {r} image. Do not move, add or remove any relief.'
ech=lambda n:'True scale: this is a huge mountain, so '+('trees, rocks and houses are tiny, only a fine texture.' if n not in(9,12,14,13) else 'rocks and crevasses are tiny, only a fine texture.')
def prompts(m):
    n,_,_,d,a,b,c=m
    p1=f"Turn this 3D terrain render into a real photograph of the same mountain: {d}, seen from a drone. {GARDE.format(r='reference')} Only replace the surfaces with real ones: {a}. {ech(n)} {fin(n)}"
    g="The first image is a 3D terrain render. The second image is the photographic style to match: same light, same colors, same materials. "
    p2=g+f"Turn the first image into a real photograph of the same mountain, {d}, seen closer from a drone. {GARDE.format(r='first')} Only replace the surfaces with real ones: {b.replace('the reference','the first image')}. {ech(n)} {fin(n)}"
    p3=g+f"Turn the first image into a real photograph of the summit of the same mountain, {d}, seen from a drone. {GARDE.format(r='first')} Only replace the surfaces with real ones: {c.replace('the reference','the first image')}. {ech(n)} {fin(n)}"
    return p1,p2,p3
OR=[2,4,5,6,7,11,10,3,8,9,12,13,14]
D={m[0]:m for m in M};N=[('1-ensemble',0,'Vue d\'ensemble'),('2-bas',2,'Le bas de la montée'),('3-haut',1,'Le haut et le sommet')]
corps='';som=''
for n in OR:
    m=D[n];dos=f'{n:02d} {m[1]}';os.makedirs(dos,exist_ok=True);P=prompts(m);txt=''
    som+=f'<a href="#m{n}" data-m="{n}">{html.escape(m[2])}</a>'
    corps+=f'<section id="m{n}"><h2>{html.escape(m[2])}</h2>'
    for i,(f,k,t) in enumerate(N):
        fn=f'{dos}/{f}.png';Image.open(f'../pack/{n}-{k}.png').save(fn)
        Image.open(fn).resize((640,360)).save(f'../pack/t.jpg',quality=80);os.makedirs('apercus',exist_ok=True);os.replace('../pack/t.jpg',f'apercus/{n}-{i+1}.jpg')
        jo=f'<b>{f}.png</b>'+('' if i==0 else ' et ton résultat de la vue d\'ensemble')
        corps+=f'<article><img src="apercus/{n}-{i+1}.jpg" alt="{html.escape(t)}"><div><h3>{i+1}. {t}</h3><p>À joindre : {jo}, dans le dossier « {dos} »</p><textarea readonly>{html.escape(P[i])}</textarea><div class="b"><button data-c>Copier le prompt</button><label><input type="checkbox" data-f="{n}-{i+1}"> Fait</label></div></div></article>'
        txt+=f'{i+1}. {t}\r\nA joindre : {f}.png'+('' if i==0 else ' + ton resultat de la vue d\'ensemble')+f'\r\n\r\n{P[i]}\r\n\r\n\r\n'
    corps+='</section>'
    open(f'{dos}/prompts.txt','w',encoding='utf-8-sig',newline='').write(txt)
open('OUVRE-MOI.html','w',encoding='utf-8').write('''<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Défi des sommets : images à générer</title><style>
*{box-sizing:border-box}body{margin:0;background:#0a0e0d;color:#eef3f1;font:16px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:32px 20px 80px}h1{font-size:34px;margin:0 0 8px}h2{font-size:28px;margin:56px 0 16px;scroll-margin-top:80px}h3{margin:0;font-size:19px}p{margin:4px 0 12px;color:#b6c2bd}ol{color:#d5dedb;padding-left:22px}nav{position:sticky;top:0;background:#0a0e0d;padding:12px 0;display:flex;flex-wrap:wrap;gap:8px;border-bottom:1px solid #26302d}nav a{color:#eef3f1;text-decoration:none;background:#1a211f;padding:6px 12px;border-radius:8px;font-size:14px}nav a.ok{background:#70bc95;color:#08120d;font-weight:600}article{display:grid;grid-template-columns:340px 1fr;gap:20px;background:#121816;border-radius:12px;padding:16px;margin-bottom:14px}article img{width:100%;border-radius:8px}textarea{width:100%;height:120px;background:#0a0e0d;color:#d5dedb;border:1px solid #2a3531;border-radius:8px;padding:10px;font:13px/1.45 Consolas,monospace;resize:vertical}.b{display:flex;gap:18px;align-items:center;margin-top:8px}button{background:#70bc95;color:#08120d;border:0;border-radius:8px;padding:10px 18px;font:600 15px inherit;font-family:inherit;cursor:pointer}label{cursor:pointer}input{width:18px;height:18px;vertical-align:-4px;accent-color:#70bc95}@media(max-width:760px){article{grid-template-columns:1fr}}</style><main><h1>13 montagnes, 39 images à générer</h1><ol><li>Format 16:9, la plus haute résolution possible, sans recadrer.</li><li>Pour chaque montagne, commence par la vue d'ensemble : les deux autres images s'en servent comme modèle.</li><li>Compare le contour avec l'image de départ. Si les crêtes ont bougé, relance.</li><li>Envoie les 3 images à Claude dès qu'une montagne est finie, en donnant son nom.</li></ol><nav>'''+som+'</nav>'+corps+'''</main><script>
document.querySelectorAll('[data-c]').forEach(function(b){b.onclick=function(){var t=b.closest('article').querySelector('textarea');t.select();var ok=function(){b.textContent='Copié';setTimeout(function(){b.textContent='Copier le prompt'},1500)};if(navigator.clipboard)navigator.clipboard.writeText(t.value).then(ok,function(){document.execCommand('copy');ok()});else{document.execCommand('copy');ok()}}});
function etat(){document.querySelectorAll('nav a').forEach(function(a){a.className=document.querySelectorAll('#m'+a.dataset.m+' input:checked').length===3?'ok':''})}
document.querySelectorAll('[data-f]').forEach(function(c){try{c.checked=localStorage.getItem('sommet-'+c.dataset.f)==='1'}catch(e){}c.onchange=function(){try{localStorage.setItem('sommet-'+c.dataset.f,c.checked?'1':'0')}catch(e){}etat()}});etat();
</script></html>''')
z=zipfile.ZipFile('../montagnes-a-generer.zip','w',zipfile.ZIP_DEFLATED)
for r,_,F in os.walk('.'):
    for f in F:
        q=os.path.join(r,f);z.write(q,os.path.relpath(q,'.'))
z.close()
