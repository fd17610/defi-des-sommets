/* Défi des sommets : écran TV. Adresse normale : données du club. Avec ?demo : exemple, les 14 montagnes à la suite. */
(function () {
  var $ = function (i) { return document.getElementById(i); }, W = 1920, H = 1080, demo = /[?&]demo/.test(location.search), A = Ascension($('asc'), { racine: '../visuel/', globe: true }), D = null, I = null, G = [], ordre = [], pas = 0, page = 0, tour = 0, fil = $('fil'), PAR = 18, horloge = 0, connu = null, neufs = [], direct = false;
  var esc = function (t) { return String(t).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }, fr = function (n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, '\u00a0'); };
  var txt = function (k, v) { document.querySelector('[data-t=' + k + ']').textContent = v; };
  /* où on est, et ce que la montagne a de particulier : affiché après la plongée */
  var INFOS = {
    'Montagne Pelée': ['Au nord de la Martinique, près de Saint-Pierre.', 'Volcan actif, connu pour son éruption de 1902. Il est classé au patrimoine mondial de l\'UNESCO depuis 2023.'],
    'La Soufrière': ['En Guadeloupe, sur l\'île de Basse-Terre.', 'Volcan actif et plus haut sommet des Petites Antilles. On l\'appelle aussi «\u00a0la Vieille Dame\u00a0».'],
    'Kosciuszko': ['Au sud-est de l\'Australie, dans les Snowy Mountains.', 'Le plus haut sommet du continent australien. L\'hiver, on y skie, de juin à septembre.'],
    'Piton des Neiges': ['Au cœur de l\'île de La Réunion.', 'Le plus haut sommet de l\'océan Indien. Ce volcan endormi domine trois\u00a0cirques\u00a0: Mafate, Cilaos et Salazie.'],
    'Etna': ['En Sicile, au sud de l\'Italie.', 'Le plus haut volcan actif d\'Europe, et l\'un des plus actifs du monde. Son altitude change au fil des éruptions.'],
    'Mont Fuji': ['Au Japon, à environ 100\u00a0km de Tokyo.', 'Le plus haut sommet du pays et une montagne sacrée. Sa dernière éruption date de 1707.'],
    'Mauna Kea': ['Sur la grande île d\'Hawaï, dans l\'océan Pacifique.', 'Mesuré depuis sa base au fond de l\'océan, il dépasse 10\u00a0000\u00a0m\u00a0: plus que l\'Everest\u00a0!'],
    'Mont Blanc': ['Dans les Alpes, entre la France et l\'Italie.', 'Le plus haut sommet des Alpes, gravi pour la première fois en 1786 par Jacques Balmat et Michel Paccard.'],
    'Vinson': ['En Antarctique, à un peu plus de 1\u00a0200\u00a0km du pôle Sud.', 'Le plus haut sommet du continent blanc, dans l\'un des endroits les plus froids de la planète.'],
    'Elbrouz': ['En Russie, dans la chaîne du Caucase.', 'Un volcan endormi à deux sommets, souvent considéré comme le toit de l\'Europe.'],
    'Kilimandjaro': ['En Tanzanie, tout près de l\'équateur.', 'Le toit de l\'Afrique. Ce volcan se dresse seul au-dessus de la savane, avec des glaciers à son sommet.'],
    'Denali': ['En Alaska, au nord-ouest de l\'Amérique du Nord.', 'Le plus haut sommet d\'Amérique du Nord, aussi appelé mont McKinley. Il y fait extrêmement froid, même au printemps.'],
    'Aconcagua': ['En Argentine, dans la cordillère des Andes.', 'Le plus haut sommet des Amériques, et le plus haut du monde en dehors de l\'Asie.'],
    'Everest': ['Dans l\'Himalaya, entre le Népal et la Chine.', 'Le toit du monde. Edmund Hillary et Tenzing Norgay ont atteint son sommet les premiers, en 1953.'] };
  var conquis = null, fete = false, LECTURE = 7700;
  var DUREE = { meilleurs: 12000, tous: 10000 };
  function taille() { var k = Math.min(innerWidth / W, innerHeight / H); $('tv').style.transform = 'translate(' + (innerWidth - W * k) / 2 + 'px,' + (innerHeight - H * k) / 2 + 'px) scale(' + k + ')'; } window.onresize = taille; taille();
  function exemple() { var B = [['Montagne Pelée', 'Martinique', 1397, 1, 5], ['La Soufrière', 'Guadeloupe', 1467, 1, 5], ['Kosciuszko', 'Australie', 2228, 0, 5], ['Piton des Neiges', 'La Réunion', 3071, 1, 5], ['Etna', 'Sicile', 3400, 1, 5], ['Mont Fuji', 'Japon', 3776, 1, 5], ['Mauna Kea', 'Hawaï', 4207, 1, 5], ['Mont Blanc', 'Alpes', 4806, 0, 10], ['Vinson', 'Antarctique', 4892, 0, 10], ['Elbrouz', 'Russie', 5642, 1, 10], ['Kilimandjaro', 'Tanzanie', 5895, 1, 10], ['Denali', 'Alaska', 6190, 0, 10], ['Aconcagua', 'Argentine', 6961, 0, 10], ['Everest', 'Népal / Chine', 8849, 0, 10]], n = tour % 14, tot = 0;
    var S = B.map(function (b, i) { var o = b[2] * b[4], g = i < n ? o : i === n ? o * .66 : 0; tot += g; return { ordre: i + 1, nom: b[0], lieu: b[1], altitude: b[2], volcan: !!b[3], grimpeurs: b[4], objectif: o, grimpe: g }; });
    var P = 'Kévin,Maëva,Ludovic,Séverine,Jordan,Océane,Mickaël,Laëtitia,Yannick,Stéphanie,Dimitri,Mélissa,Cédric,Audrey,Steeve,Coralie,Rudy,Nadège,Teddy,Vanessa,Fabrice,Gaëlle,Loïc,Prisca,Willy,Jessica,Hugues,Tatiana,Alex,Christophe,Anaïs,Bruno'.split(','), som = 0; P = P.map(function (p, i) { var w = Math.pow(1 - i / 36, 2) + .03; som += w; return { pseudo: p, w: w, e: .15 + (i * 37 % 70) / 100 }; });
    P.forEach(function (p) { p.total = Math.round(tot * p.w / som); p.escalier = Math.round(p.total * p.e); p.tapis = p.total - p.escalier; });
    return { ouvert: true, total: tot, jour: 1840, grimpeurs: 32, sommets: S, participants: P, anonymes: { nombre: 0, total: 0 }, recents: P.slice(4, 12).map(function (p, i) { return { pseudo: p.pseudo, machine: i % 2 ? 'ESCALIER' : 'TAPIS', metres: 120 + i * 43, le: new Date(Date.now() - i * 6e5).toISOString() }; }), dernier: n ? { ordre: n, le: new Date().toISOString() } : null }; }
  function charge(fini) { if (demo) { $('ex').hidden = false; recoit(exemple()); fini(); return; }
    var x = new XMLHttpRequest(); x.open('POST', CONFIG.url + '/rest/v1/rpc/tableau_tv'); x.setRequestHeader('apikey', CONFIG.cle); x.setRequestHeader('Content-Type', 'application/json'); x.timeout = 20000;
    x.onload = function () { var j = null; try { j = JSON.parse(x.responseText); } catch (e) {} if (x.status === 200 && j && j.sommets) { try { localStorage.setItem('sommets.tv', x.responseText); } catch (e) {} recoit(j); fini(); } else x.onerror(); };
    x.onerror = x.ontimeout = function () { if (!D) { try { var g = JSON.parse(localStorage.getItem('sommets.tv')); if (g) { recoit(g); fini(); return; } } catch (e) {} setTimeout(function () { charge(fini); }, 15000); } }; x.send('{}'); }
  function recoit(d) { D = d; I = A.donnees(d); var s = I.sommet, n = s.grimpeurs, L = d.sommets, faits = L.filter(function (x) { return x.grimpe >= x.objectif; }).length;
    txt('nom', s.nom); txt('lieu', s.lieu + (s.volcan ? ', volcan' : '') + ', sommet ' + s.ordre + ' sur ' + L.length); txt('pos', fr(I.pos) + ' m'); txt('sur', 'sur ' + fr(s.altitude) + ' m');
    $('sousT').innerHTML = 'Cordée de ' + n + '\u00a0: ' + fr(s.grimpe) + ' m grimpés sur ' + fr(s.objectif) + ' m';
    $('jour').innerHTML = d.jour ? '<b>+' + fr(d.jour) + ' m</b>grimpés aujourd\'hui' : '';
    txt('ou', I.fini ? 'Au sommet !' : 'Entre ' + I.avant[1] + ' et ' + I.camp[1] + ', à ' + fr(I.pos) + ' m'); txt('camp', I.camp[1]); txt('reste', fr(Math.max(0, I.camp[0] - I.pos) * n) + ' m'); $('bc').style.width = 100 * (I.pos - I.avant[0]) / (I.camp[0] - I.avant[0]) + '%';
    txt('route', (faits === 0 ? 'Premier sommet en cours' : faits === 1 ? '1 sommet conquis' : faits + ' sommets conquis') + ', ' + fr(d.total) + ' m grimpés depuis le départ');
    [['ta', 'tapis'], ['es', 'escalier']].forEach(function (q) { var l = d.participants.filter(function (g) { return g[q[1]] > 0; }).sort(function (a, b) { return b[q[1]] - a[q[1]]; }).slice(0, 5); $(q[0]).innerHTML = l.length ? l.map(function (g, i) { return '<div class="rang' + (i ? '' : ' un') + '" style="--i:' + i + '"><em>' + (i + 1) + '</em><span>' + esc(g.pseudo) + '</span><span>' + fr(g[q[1]]) + ' m</span><u><i style="width:' + 100 * g[q[1]] / l[0][q[1]] + '%"></i></u></div>'; }).join('') : '<p class="q">Personne pour l\'instant. À toi de jouer !</p>'; });
    G = d.participants.slice(); if (d.anonymes && d.anonymes.nombre) G.push({ pseudo: d.anonymes.nombre === 1 ? '1 grimpeur discret' : d.anonymes.nombre + ' grimpeurs discrets', total: d.anonymes.total, anon: 1 });
    var f = d.recents.map(function (r) { return '<span><b>' + esc(r.pseudo || 'Un adhérent') + '</b> +' + fr(r.metres) + ' m ' + (r.machine === 'TAPIS' ? 'au tapis' : 'à l\'escalier') + '</span>'; }).join('') || '<span><b>Tapis incliné ou escalier</b> : chaque mètre fait monter la cordée</span>'; while (f.length < 1100) f += f; if (fil.contenu !== f) { fil.contenu = f; fil.innerHTML = f + f; fil.style.animationDuration = Math.max(20, fil.offsetWidth / 2 / 75) + 's'; }
    var a = d.dernier && new Date(d.dernier.le).getTime() > Date.now() - 48 * 3600e3; if (a) { var c = L[d.dernier.ordre - 1], su = L[d.dernier.ordre]; txt('fin', c.nom + ', ' + fr(c.altitude) + ' m'); txt('suite', su ? 'Prochain départ : ' + su.nom + ', ' + fr(su.altitude) + ' m' : 'Le club a conquis les 14 sommets !'); }
    if (!demo) neufs = neufs.concat(A.nouveautes(d)).slice(-4); ordre = (demo && a ? ['arrivee'] : []).concat(['globe', 'montagne'], demo ? ['cordee'] : ['sommets'], ['globe', 'montagne'], demo ? ['sommets'] : [], d.participants.length ? ['meilleurs', 'tous'] : [], !demo && a ? ['arrivee'] : []);
    txt('nom2', s.nom); txt('lieu2', s.lieu + (s.volcan ? ', volcan' : '') + ', sommet ' + s.ordre + ' sur ' + L.length); txt('alt', fr(s.altitude) + ' m'); var inf = INFOS[s.nom] || ['', '']; txt('ou2', inf[0]); txt('info', inf[1]);
    if (!demo) { var der = d.dernier ? d.dernier.ordre : 0; if (conquis !== null && der > conquis) fete = true; conquis = der; } txt('etape', faits === L.length ? 'Les 14 sommets sont conquis' : 'Étape ' + s.ordre + ' sur ' + L.length + '\u00a0: ' + s.lieu);
    $('etapes').innerHTML = L.map(function (x) { var f = x.grimpe >= x.objectif; return '<li class="' + (f ? 'ok' : x === s ? 'ici' : '') + '"><i></i><span>' + esc(x.nom) + '</span><b>' + fr(x.altitude) + ' m</b></li>'; }).join(''); }
  function lister() { var n = Math.max(1, Math.ceil(G.length / PAR)), rang = 0; page = page % n; txt('pages', D.grimpeurs + (D.grimpeurs > 1 ? ' participants' : ' participant') + (n > 1 ? ', page ' + (page + 1) + ' sur ' + n : '')); $('li').innerHTML = G.slice(page * PAR, page * PAR + PAR).map(function (g, i) { var p = page * PAR + i; return '<div class="pers' + (p < 3 && !g.anon ? ' pod' : '') + '" style="--i:' + i % 9 + '"><em>' + (g.anon ? '' : page * PAR + i + 1) + '</em><span>' + esc(g.pseudo) + '</span><span>' + fr(g.total) + ' m</span><u><i style="width:' + (g.anon ? 0 : 100 * g.total / G[0].total) + '%"></i></u></div>'; }).join(''); }
  /* les grimpeurs n'apparaissent que si des mètres viennent d'être validés (en exemple, on fait comme si) */
  function annonces() { var L = demo ? D.recents.slice(0, 2).reverse() : neufs; neufs = []; return L; }
  /* le globe suit son film : la liste, puis la plongée, puis le texte. Vidéo lente ou refusée par l'appareil : les images fixes prennent le relais, jamais d'écran vide. */
  var suivi = 0, cache = 0;
  /* la page redevient visible : on reprend au globe */
  document.addEventListener('visibilitychange', function () { if (document.hidden) { cache = Date.now(); return; } if (cache && Date.now() - cache > 3000 && D && ordre.length) { if (!saut) saut = vraie(pas); pas = Math.max(0, ordre.indexOf('globe')); montre(); } });
  function globe() { var g = A.film(), e = document.querySelector('[data-v=globe]'), t0 = Date.now(), der = -1, fige = t0, lu = 0, parti = false, fixe = 0; e.classList.remove('plonge', 'arrive'); suivi = setInterval(function () { var t = g.v.currentTime, h = Date.now();
    if (!fixe) { if (t !== der) { der = t; fige = h; } if (t > .05 && t < 8) parti = true; if (!parti) t = 0; e.classList.toggle('plonge', t > 6.1); e.classList.toggle('arrive', t > 8.3); if (t > 8.3 && !lu) lu = h;
      if (!lu && (g.panne || g.refus || (parti ? h - fige > 4000 : h - t0 > 12000))) fixe = Math.max(h, t0 + 5000); }
    else if (!lu && h >= fixe) { e.classList.add('plonge'); if (!g.vu || g.vu !== t0) { g.vu = t0; g.secours(); } if (h > fixe + 900) { e.classList.add('arrive'); lu = h; } }
    if (lu && h - lu > LECTURE) { clearInterval(suivi); suivante(); } }, 100); }
  function montre() { clearInterval(suivi); clearTimeout(horloge); var avant = direct; direct = !demo && neufs.length > 0; if (direct && !avant && !saut) saut = vraie(pas);
    var v = direct ? 'cordee' : ordre[pas], L = document.querySelectorAll('.vue'), glisse = v === 'montagne' && !!document.querySelector('.arrive.on'); document.querySelector('[data-v=montagne]').classList.toggle('fixe', glisse); $('fondu').className = v; for (var i = 0; i < L.length; i++) L[i].className = L[i].className.replace(' on', '') + (L[i].getAttribute('data-v') === v ? ' on' : ''); if (v === 'tous') lister();
    var t = A.vue(v === 'meilleurs' || v === 'tous' ? 'fond' : v, v === 'cordee' ? { annonces: annonces() } : null); clearTimeout(horloge); if (v === 'globe') globe(); else horloge = setTimeout(suivante, DUREE[v] || t); retenir(); }
  /* le globe et la montagne reviennent avant chaque partie ; « vraie » donne la prochaine autre vue, ou 0 */
  var saut = 0; function vraie(i) { while (ordre[i] === 'globe' || ordre[i] === 'montagne') i++; return i < ordre.length ? i : 0; }
  function retenir() { if (!direct && ordre[pas] !== 'globe' && ordre[pas] !== 'montagne') try { localStorage.setItem('sommets.suite', JSON.stringify([ordre[pas], page])); } catch (e) {} }
  function reprise() { if (demo) return; try { var r = JSON.parse(localStorage.getItem('sommets.suite')), i = r ? ordre.indexOf(r[0]) : -1; if (i < 1) return; if (r[0] === 'tous' && r[1] + 1 < Math.ceil(G.length / PAR)) { saut = i; page = r[1] + 1; } else saut = vraie(i + 1); } catch (e) {} }
  function suivante() { if (direct) { var f = fete ? ordre.indexOf('arrivee') : -1; fete = false; if (f >= 0) saut = 0; pas = f >= 0 ? f : 0; montre(); return; }
    if (ordre[pas] === 'tous') { if (page + 1 < Math.ceil(G.length / PAR)) { page++; montre(); return; } page = 0; }
    if (ordre[pas] === 'globe') pas++; else if (saut) { pas = Math.min(saut, ordre.length - 1); saut = 0; } else pas++;
    if (pas >= ordre.length) { pas = 0; if (demo) { tour++; recoit(exemple()); } else { charge(montre); return; } } montre(); }
  /* toutes les 20 secondes : quelqu'un a-t-il avancé ? Si oui, on le montre tout de suite */
  function guette() { if (demo) return; var x = new XMLHttpRequest(); x.open('POST', CONFIG.url + '/rest/v1/rpc/pouls'); x.setRequestHeader('apikey', CONFIG.cle); x.setRequestHeader('Content-Type', 'application/json'); x.timeout = 15000; x.onload = function () { if (x.status !== 200) return; var t = x.responseText, avant = connu; connu = t; if (avant && avant !== t) charge(function () { if (neufs.length) montre(); }); }; x.send('{}'); }
  if (!demo) setInterval(guette, 20000);
  document.querySelector('[data-t=sous]').id = 'sousT';
  if (demo) tour = Math.max(0, (parseInt((location.search.match(/demo=(\d+)/) || [])[1], 10) || 1) - 1);
  (function () { var n = tour + 1; if (!demo) try { n = JSON.parse(localStorage.getItem('sommets.tv')).sommets.filter(function (x) { return x.grimpe < x.objectif; })[0].ordre; } catch (e) { n = 1; } $('asc').style.background = '#04080a url(../visuel/globe/' + ((n - 1) % 14 + 1) + '-d.webp?v=1) 0 0/100% 100%'; })(); /* le globe est à l'écran avant même les données */
  charge(function () { reprise(); if (demo) pas = ordre.indexOf('globe'); montre(); guette(); });
  window.TV = { A: A, va: function (n) { pas = Math.max(0, ordre.indexOf(n)); montre(); }, guette: guette };
})();
