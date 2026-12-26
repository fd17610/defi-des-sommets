/* Défi des sommets : fonctions communes aux pages adhérent et admin */
var $ = function (i) { return document.getElementById(i); };
var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
var fr = function (n) { return Math.round(Number(n) || 0).toString().replace(/\B(?=(\d{3})+$)/g, '\u00a0'); };
var nombre = function (t) { t = String(t).replace(/[\s\u00a0\u202f]/g, '').replace(',', '.'); return /^\d+(\.\d+)?$/.test(t) ? Number(t) : NaN; };
var quand = function (d) { return new Date(d).toLocaleString('fr-FR', { timeZone: 'America/Martinique', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); };
var garde = {
  lire: function (k) { try { return JSON.parse(localStorage.getItem('sommets.' + k)); } catch (e) { return null; } },
  mettre: function (k, v) { try { v == null ? localStorage.removeItem('sommets.' + k) : localStorage.setItem('sommets.' + k, JSON.stringify(v)); } catch (e) {} }
};
async function appel(chemin, options) {
  var o = options || {}, h = Object.assign({ apikey: CONFIG.cle }, o.headers), stop = new AbortController(), t = setTimeout(function () { stop.abort(); }, o.delai || 20000), r;
  try { r = await fetch(CONFIG.url + chemin, { method: o.method || 'POST', headers: h, body: o.body, signal: stop.signal }); }
  catch (e) { throw new Error('RESEAU'); } finally { clearTimeout(t); }
  return r;
}
/* appelle une fonction de la base ; jetonEquipe : connexion d'un coach */
async function base(nom, donnees, jetonEquipe) {
  var h = { 'Content-Type': 'application/json' }; if (jetonEquipe) h.Authorization = 'Bearer ' + jetonEquipe;
  var r = await appel('/rest/v1/rpc/' + nom, { headers: h, body: JSON.stringify(donnees || {}) }), t = await r.text(), j = null;
  try { j = t ? JSON.parse(t) : null; } catch (e) {}
  if (!r.ok) { var x = new Error(r.status === 401 ? 'EXPIRE' : (j && j.message) || 'BASE'); throw x; }
  return j;
}
function message(texte, mauvais) { var m = $('message'); m.textContent = texte; m.className = 'montre' + (mauvais ? ' mal' : ''); clearTimeout(message.t); message.t = setTimeout(function () { m.className = ''; }, 5000); }
async function occupe(b, f) { if (b.disabled) return; b.disabled = true; b.setAttribute('aria-busy', 'true'); try { return await f(); } finally { b.disabled = false; b.removeAttribute('aria-busy'); } }
