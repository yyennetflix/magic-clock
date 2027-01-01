/* Optional offline shell, served from the same HTTPS directory. */
var CACHE='magic-clock-shell-v31';
self.addEventListener('install',function(event){event.waitUntil(caches.open(CACHE).then(function(cache){return cache.addAll(['./','./index.html']);}).then(function(){return self.skipWaiting();}));});
self.addEventListener('activate',function(event){event.waitUntil(caches.keys().then(function(keys){return Promise.all(keys.filter(function(key){return key.indexOf('magic-clock-shell-')===0&&key!==CACHE;}).map(function(key){return caches.delete(key);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener('fetch',function(event){
 var url=new URL(event.request.url);
 if(event.request.method!=='GET'||url.origin!==self.location.origin)return;
 if(event.request.mode==='navigate'||url.pathname.endsWith('/index.html')){
 event.respondWith(fetch(event.request,{cache:'no-cache'}).catch(function(){return fetch(event.request);}).then(function(response){if(response.ok){var copy=response.clone();caches.open(CACHE).then(function(cache){return cache.put(event.request,copy);});}return response;}).catch(function(){return caches.match(event.request).then(function(hit){return hit||caches.match('./index.html');});}));}
});
