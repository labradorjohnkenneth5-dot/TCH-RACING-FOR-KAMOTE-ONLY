const V='tch-d5dfddd15d',F=["./", "f0.woff2", "f1.woff2", "f2.woff2", "f3.woff2", "f4.woff2", "f5.woff2", "f6.woff2", "f7.woff2", "f8.woff2", "f9.woff2", "fonts.css", "icon-180.png", "icon-192.png", "icon-512.png", "index.html", "manifest.webmanifest", "three.min.js"];
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('tch-')&&n!==V).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{if(e.request.method==='GET'&&new URL(e.request.url).origin===location.origin)e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
