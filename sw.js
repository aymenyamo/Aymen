const C='calc-v5',F=['./','index.html','manifest.json','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const save=(k,r)=>{if(r&&(r.ok||r.type==='opaque')){const c=r.clone();caches.open(C).then(x=>x.put(k,c))}return r};
self.addEventListener('fetch',e=>{
 const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);
 if(u.pathname.includes('/rafiqa/'))return;
 if(u.origin===location.origin&&u.searchParams.has('fresh')){
  e.respondWith(fetch(u.pathname,{cache:'no-store'}).then(r=>{if(r.ok){const a=r.clone(),b=r.clone();caches.open(C).then(x=>{x.put('./',a);x.put('index.html',b)})}return r}));return}
 if(q.mode==='navigate'){e.respondWith(caches.match('./').then(r=>r||caches.match('index.html')).then(r=>r||fetch(q).then(n=>save('./',n))));return}
 e.respondWith(caches.match(q).then(r=>r||fetch(q).then(n=>save(q,n))));
});
