/* Défi des sommets : page adhérent */
{
var jeton = garde.lire('jeton'), infos = null, carnet = null, machine = null, fichier = null, empreinte = null, idEnvoi = null, nouveau = true;
var ERREURS = { PSEUDO: 'Le pseudo doit faire 2 à 24 lettres ou chiffres.', CODE_FAIBLE: 'Choisis un code de 6 chiffres moins facile à deviner.', PSEUDO_PRIS: 'Ce pseudo est déjà pris. Si c\'est le tien, choisis « J\'ai un compte ».', REFUSE: 'Pseudo ou code incorrect.', BLOQUE: 'Trop d\'essais. Réessaie dans 15 minutes ou demande à un coach.', PATIENTE: 'Trop d\'envois d\'un coup. Réessaie dans un moment.', FERME: 'Le défi n\'est pas ouvert pour le moment.', METRES: 'Vérifie le nombre : il est vide, trop petit ou trop grand.', PHOTO: 'La photo n\'est pas arrivée. Appuie encore sur Envoyer.', RESEAU: 'Pas de connexion. Rien n\'est perdu : réessaie.', INCONNU: 'Envoi introuvable. Recommence.' };
var dire = function (e) { return ERREURS[e] || 'Un problème est survenu. Réessaie.'; };
var PAGES = ['pEntree', 'pCode', 'pAccueil', 'pAscension', 'pAjout', 'pFini'], ici = null;
function page(p) { ici = p; PAGES.forEach(function (x) { $(x).hidden = x !== p; }); document.querySelector('.tete').hidden = p === 'pAscension'; $('bas').hidden = p !== 'pAccueil' && p !== 'pAscension'; $('nProfil').setAttribute('aria-pressed', p === 'pAccueil'); $('nAsc').setAttribute('aria-pressed', p === 'pAscension'); window.scrollTo(0, 0); }

function montreInfos() {
  var S = infos.sommets, s = S.filter(function (x) { return x.grimpe < x.objectif; })[0], fini = !s; if (fini) s = S[S.length - 1];
  var fond = MONTAGNES[s.ordre].c; document.querySelector('.tete').style.backgroundImage = 'url(visuel/m/' + s.ordre + '-0.webp),linear-gradient(' + fond.join(',') + ')'; $('somNom').textContent = s.nom; $('somBarre').style.width = 100 * s.grimpe / s.objectif + '%';
  $('somTexte').textContent = fini ? 'Les 14 sommets sont conquis !' : 'Cordée à ' + fr(s.grimpe / s.grimpeurs) + ' m sur ' + fr(s.altitude) + ' m. Sommet ' + s.ordre + '/' + S.length;
  $('sommets').innerHTML = S.map(function (x) { var ok = x.grimpe >= x.objectif; return '<div class="som ' + (ok ? 'ok' : x === s ? 'ici' : '') + '"><span>' + esc(x.nom) + (ok ? ', conquis' : x === s ? ', en cours' : '') + '</span><span>' + fr(x.altitude) + ' m</span></div>'; }).join('');
}
async function chargeInfos() { try { infos = await base('infos_defi'); montreInfos(); } catch (e) { $('somTexte').textContent = 'Pas de connexion pour le moment.'; } }

function montreCarnet() {
  var c = carnet; $('qui').textContent = c.pseudo; $('mTotal').textContent = fr(c.total) + ' m';
  $('mPlace').innerHTML = c.place ? 'Place<b>' + esc(c.place) + ' / ' + esc(c.participants) + '</b>' : '';
  if (infos) { var S = infos.sommets, faits = S.filter(function (s) { return s.altitude <= c.total; }), n = S[faits.length], av = faits.length ? faits[faits.length - 1].altitude : 0;
    $('pTitre').textContent = (faits.length ? 'À toi seul, tu as déjà grimpé : ' + faits[faits.length - 1].nom + '. ' : '') + (n ? 'Encore ' + fr(n.altitude - c.total) + ' m pour ' + n.nom + '.' : 'Plus haut que l\'Everest !');
    $('pBarre').style.width = (n ? 100 * (c.total - av) / (n.altitude - av) : 100) + '%'; $('bAjout').disabled = !infos.ouvert; $('ferme').hidden = infos.ouvert; }
  $('classement2').checked = c.classement;
  var ST = { VALIDE: ['V', 'Validé'], ATTENTE: ['A', 'En attente d\'un coach'], REFUSE: ['R', 'Refusé'] };
  $('efforts').innerHTML = c.efforts.length ? c.efforts.map(function (e) { var s = ST[e.statut]; return '<div class="eff"><b>' + (e.machine === 'TAPIS' ? 'Tapis incliné' : 'Escalier') + '</b><span class="m">' + fr(e.metres) + ' m</span><span class="petit">' + quand(e.le) + '</span><span class="s ' + s[0] + '">' + s[1] + '</span>' + (e.motif ? '<span class="d petit">Coach : ' + esc(e.motif) + '</span>' : '') + '</div>'; }).join('') : '<p class="petit" style="margin-top:10px">Aucune séance pour l\'instant. Ta première photo lance ta montée.</p>';
}
async function accueil() {
  await chargeInfos();
  if (!jeton) { page('pEntree'); return; }
  try { carnet = await base('mon_carnet', { p_jeton: jeton }); garde.mettre('carnet', carnet); }
  catch (e) {
    if (e.message === 'SESSION') { jeton = null; garde.mettre('jeton', null); garde.mettre('carnet', null); page('pEntree'); mode(false); $('eEntree').textContent = 'Reconnecte-toi avec ton pseudo et ton code.'; return; }
    carnet = garde.lire('carnet'); message(dire(e.message), true); if (!carnet) { $('eEntree').textContent = dire(e.message); page('pEntree'); return; }
  }
  if (carnet.changer_code) { $('annuleCode').hidden = true; page('pCode'); return; }
  montreCarnet(); page('pAccueil'); installer();
}
function mode(n) { nouveau = n; $('oNouveau').setAttribute('aria-pressed', n); $('oDeja').setAttribute('aria-pressed', !n); $('lClass').hidden = !n; $('eEntree').textContent = ''; $('bEntree').textContent = n ? 'Rejoindre la cordée' : 'Me connecter'; $('code').autocomplete = n ? 'new-password' : 'current-password'; $('aEntree').textContent = n ? 'Un pseudo suffit, pas besoin de ton nom. Note bien ton code.' : 'Code oublié ? Un coach t\'en donne un nouveau et tu gardes toutes tes séances.'; }
$('oNouveau').onclick = function () { mode(true); }; $('oDeja').onclick = function () { mode(false); };
$('fEntree').onsubmit = function (ev) { ev.preventDefault(); occupe($('bEntree'), async function () { try {
  var d = { p_pseudo: $('pseudo').value, p_code: $('code').value }; if (nouveau) d.p_classement = $('classement').checked;
  var r = await base(nouveau ? 'inscrire' : 'connecter', d); if (r.erreur) { $('eEntree').textContent = dire(r.erreur); return; }
  jeton = r.jeton; garde.mettre('jeton', jeton); $('code').value = ''; $('eEntree').textContent = ''; await accueil();
} catch (e) { $('eEntree').textContent = dire(e.message); } }); };
$('fCode').onsubmit = function (ev) { ev.preventDefault(); occupe($('bCode'), async function () { try { var r = await base('changer_code', { p_jeton: jeton, p_code: $('code2').value }); if (r.erreur) { $('eCode').textContent = dire(r.erreur); return; } $('code2').value = ''; $('eCode').textContent = ''; message('Nouveau code enregistré.'); await accueil(); } catch (e) { $('eCode').textContent = dire(e.message); } }); };
$('bChange').onclick = function () { $('annuleCode').hidden = false; page('pCode'); }; $('annuleCode').onclick = function () { page('pAccueil'); };
$('bSort').onclick = async function () { try { await base('deconnecter', { p_jeton: jeton }); } catch (e) {} jeton = null; garde.mettre('jeton', null); garde.mettre('carnet', null); $('qui').textContent = ''; mode(false); page('pEntree'); };
$('classement2').onchange = async function () { var c = this; try { await base('regler_classement', { p_jeton: jeton, p_oui: c.checked }); message(c.checked ? 'Ton pseudo s\'affichera sur la télé.' : 'Ton pseudo ne s\'affiche plus.'); } catch (e) { c.checked = !c.checked; message(dire(e.message), true); } };

/* envoi d'une séance */
function choisir(m) { machine = m; $('mT').setAttribute('aria-pressed', m === 'TAPIS'); $('mE').setAttribute('aria-pressed', m === 'ESCALIER'); $('suite').hidden = !m; if (!m) return;
  $('modele').innerHTML = m === 'TAPIS' ? '<div>ÉCART<br>mètres<b>240</b></div><p>Le bon chiffre est sous <strong>Écart, mètres</strong>, à côté de la petite montagne.</p>' : '<div class="vert">étages<b>40.50</b>DISTANCE</div><p>Le bon chiffre est au-dessus de <strong>Distance</strong>, sous le mot <strong>étages</strong>.</p>';
  $('lValeur').textContent = m === 'TAPIS' ? 'Écart affiché, en mètres' : 'Nombre d\'étages affiché'; idEnvoi = null; calcul(); }
function metres() { var v = nombre($('valeur').value); return machine === 'TAPIS' ? v : v * infos.metres_par_etage; }
function calcul() { var m = metres(); $('calcul').textContent = m > 0 ? (machine === 'TAPIS' ? '= ' : '= ') + fr(m) + ' m' : ''; }
$('mT').onclick = function () { choisir('TAPIS'); }; $('mE').onclick = function () { choisir('ESCALIER'); }; $('valeur').oninput = function () { idEnvoi = null; calcul(); };
$('bAjout').onclick = function () { fichier = empreinte = idEnvoi = null; $('photo').value = $('valeur').value = ''; $('iPhoto').hidden = true; $('tPhoto').hidden = false; $('eAjout').textContent = ''; choisir(null); page('pAjout'); };
$('retour').onclick = function () { page('pAccueil'); };
function reduire(f) { return new Promise(function (ok, non) { var u = URL.createObjectURL(f), i = new Image(); i.onload = function () { var k = Math.min(1, 1400 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement('canvas'); c.width = Math.round(i.naturalWidth * k); c.height = Math.round(i.naturalHeight * k); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); URL.revokeObjectURL(u); c.toBlob(function (b) { b ? ok(b) : non(new Error('IMAGE')); }, 'image/jpeg', .78); }; i.onerror = function () { URL.revokeObjectURL(u); non(new Error('IMAGE')); }; i.src = u; }); }
$('photo').onchange = async function () { var f = this.files[0]; if (!f) return; $('eAjout').textContent = ''; fichier = null; try { var b = await reduire(f), h = await crypto.subtle.digest('SHA-256', await f.arrayBuffer()); empreinte = Array.from(new Uint8Array(h)).map(function (x) { return x.toString(16).padStart(2, '0'); }).join(''); fichier = b; idEnvoi = null; $('iPhoto').src = URL.createObjectURL(b); $('iPhoto').hidden = false; $('tPhoto').hidden = true; } catch (e) { $('eAjout').textContent = 'Cette photo ne s\'ouvre pas. Reprends-la.'; } };
var uuid = function () { return crypto.randomUUID ? crypto.randomUUID() : '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, function (c) { return (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16); }); };
$('bEnvoi').onclick = function () { var b = this; occupe(b, async function () {
  var v = nombre($('valeur').value), m = metres(), E = $('eAjout'); E.textContent = '';
  if (!fichier) { E.textContent = 'Il manque la photo de l\'écran.'; return; }
  if (!(m >= 1) || m > infos.max) { E.textContent = ERREURS.METRES; return; }
  b.textContent = 'Envoi…';
  try {
    if (!idEnvoi) idEnvoi = uuid();
    var r = await base('preparer_effort', { p_jeton: jeton, p_id: idEnvoi, p_machine: machine, p_valeur: v, p_empreinte: empreinte }); if (r.erreur) { E.textContent = dire(r.erreur); return; }
    if (r.statut === 'DEPOT') { var d = await appel('/storage/v1/object/photos/' + r.photo, { headers: { 'Content-Type': 'image/jpeg' }, body: fichier, delai: 60000 });
      /* 400 ou 409 : la photo est peut-être déjà arrivée, la base le vérifie juste après */
      if (!d.ok && d.status !== 400 && d.status !== 409) { E.textContent = ERREURS.PHOTO; return; }
      r = await base('confirmer_effort', { p_jeton: jeton, p_id: idEnvoi }); if (r.erreur) { E.textContent = dire(r.erreur); return; } }
    $('fMetres').textContent = '+' + fr(r.metres) + ' m'; $('fTitre').textContent = r.statut === 'VALIDE' ? 'Bien grimpé !' : 'C\'est envoyé !'; $('fTexte').textContent = r.statut === 'VALIDE' ? 'Tes mètres font déjà avancer la cordée.' : 'Un coach vérifie ta photo, puis tes mètres comptent pour la cordée.';
    idEnvoi = null; fichier = null; page('pFini');
  } catch (e) { if (e.message === 'SESSION') { await accueil(); return; } E.textContent = dire(e.message); } finally { b.textContent = 'Envoyer'; }
}); };
$('bFini').onclick = function () { occupe(this, accueil); };

/* l'ascension : le même dessin que sur la télé */
var asc = null, tableau = null, cl = 'total', suite = ['montagne', 'cordee', 'sommets'], vue = 0, dernier = 0, lu = 0, DUR = [15, 13, 13];
var calme = window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;
function choisirVue(i) { vue = i; asc.vue(suite[i]); if (calme) { asc.temps(9); asc.fige = true; setTimeout(function () { asc.dessine(); }, 50); } document.querySelectorAll('[data-vue]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.vue === suite[i]); }); }
function classement() { document.querySelectorAll('[data-cl]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.cl === cl); }); var L = tableau.participants.filter(function (g) { return g[cl] > 0; }).sort(function (a, b) { return b[cl] - a[cl]; }), n = tableau.anonymes.nombre;
  $('liste').innerHTML = (L.map(function (g, i) { return '<div class="cl' + (carnet && jeton && carnet.pseudo === g.pseudo ? ' moi2' : '') + '"><em>' + (i + 1) + '</em><span>' + esc(g.pseudo) + '</span><b>' + fr(g[cl]) + ' m</b></div>'; }).join('') || '<p class="petit">Personne pour l\'instant. À toi de jouer !</p>') + (n && cl === 'total' ? '<div class="cl"><em></em><span>' + (n === 1 ? '1 grimpeur discret' : n + ' grimpeurs discrets') + '</span><b>' + fr(tableau.anonymes.total) + ' m</b></div>' : ''); }
async function lireTableau() { tableau = await base('tableau_tv'); lu = Date.now(); var i = asc.donnees(tableau), n = i.sommet.grimpeurs; $('cTitre').textContent = i.fini ? 'Dernier sommet' : 'Prochain camp'; $('cNom').textContent = i.camp[1]; $('cReste').textContent = fr(Math.max(0, i.camp[0] - i.pos) * n) + ' m'; $('cBarre').style.width = Math.max(0, Math.min(100, 100 * (i.pos - i.avant[0]) / (i.camp[0] - i.avant[0]))) + '%';
  $('cJour').textContent = i.sommet.nom + ' : ' + fr(i.pos) + ' m sur ' + fr(i.sommet.altitude) + ' m.' + (tableau.jour ? ' Aujourd\'hui, le club a grimpé ' + fr(tableau.jour) + ' m.' : ''); classement(); }
async function ascension() { page('pAscension'); $('bRejoindre').hidden = !!jeton; $('bas').hidden = !jeton; if (!asc) { asc = Ascension($('scene'), { racine: 'visuel/', mobile: true }); requestAnimationFrame(anime); }
  try { await lireTableau(); if (calme) { await new Promise(function (ok) { setTimeout(ok, 900); }); } choisirVue(vue); } catch (e) { message(dire(e.message), true); } }
function anime(t) { requestAnimationFrame(anime); if (ici !== 'pAscension' || !tableau || calme || t - dernier < 30) return; var dt = Math.min(.1, (t - dernier) / 1000); dernier = t; asc.avance(dt); if (asc.temps() > DUR[vue]) choisirVue((vue + 1) % 3); asc.dessine(); if (Date.now() - lu > 90000) { lu = Date.now(); lireTableau().catch(function () {}); } }
$('nAsc').onclick = ascension; $('voirSans').onclick = ascension; $('nProfil').onclick = accueil; $('bRejoindre').onclick = function () { page('pEntree'); }; $('scene').onclick = function () { if (tableau) choisirVue((vue + 1) % 3); };
document.querySelectorAll('[data-vue]').forEach(function (b) { b.onclick = function () { if (tableau) choisirVue(suite.indexOf(b.dataset.vue)); }; });
document.querySelectorAll('[data-cl]').forEach(function (b) { b.onclick = function () { cl = b.dataset.cl; if (tableau) classement(); }; });

/* garder l'appli sur l'écran d'accueil */
var invite = null, UA = navigator.userAgent, pomme = /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); invite = e; if (ici === 'pAccueil') installer(); });
window.addEventListener('appinstalled', function () { $('inst').hidden = true; message('L\'appli est sur ton téléphone.'); });
function installer() { var app = navigator.standalone || matchMedia('(display-mode: standalone)').matches, plus = garde.lire('plusTard') || 0; if (app || Date.now() - plus < 7 * 864e5 || (!pomme && !invite && !/Android/.test(UA))) { $('inst').hidden = true; return; }
  $('inst').hidden = false; $('iOui').hidden = !invite; $('iListe').hidden = !!invite; $('iTexte').textContent = invite ? 'Elle s\'ouvre d\'un appui, sans rescanner le QR code.' : 'Elle s\'ouvrira d\'un appui, sans rescanner le QR code :';
  if (!invite) $('iListe').innerHTML = pomme ? '<li>Ouvre cette page dans Safari, puis appuie sur Partager (le carré avec la flèche).</li><li>Choisis « Sur l\'écran d\'accueil », puis Ajouter.</li><li>À la première ouverture, reconnecte-toi avec ton pseudo et ton code.</li>' : '<li>Appuie sur les trois points du navigateur.</li><li>Choisis « Ajouter à l\'écran d\'accueil » ou « Installer l\'application ».</li>'; }
$('iOui').onclick = async function () { if (!invite) return; var i = invite; invite = null; i.prompt(); try { await i.userChoice; } catch (e) {} $('inst').hidden = true; }; $('iNon').onclick = function () { garde.mettre('plusTard', Date.now()); $('inst').hidden = true; };
mode(true); accueil();
}
