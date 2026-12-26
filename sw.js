// Caisse Épicerie : fonctionnement hors ligne
const VERSION='caisse-2026.12.26-2';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);const base=new URL('./',self.registration.scope).pathname;
  // La démo (dossier demo/) n'est jamais mise en cache ni servie par ce fichier
  if(u.origin===location.origin&&u.pathname.startsWith(base+'demo/'))return;
  // Page de l'appli : réseau d'abord pour recevoir les mises à jour, cache si hors ligne
  if(r.mode==='navigate'||(u.origin===location.origin&&u.pathname.endsWith('.html'))){
    e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(VERSION).then(k=>k.put('./index.html',c));return res}).catch(()=>caches.match('./index.html')));return}
  // Polices, lecteur Excel et scanner : cache d'abord
  e.respondWith(caches.match(r).then(hit=>hit||fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const c=res.clone();caches.open(VERSION).then(k=>k.put(r,c))}return res})))});
