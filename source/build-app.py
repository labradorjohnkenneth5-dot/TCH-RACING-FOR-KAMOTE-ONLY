# makes the installable phone app in app/ from index.html
import re,os,json,hashlib
D=os.path.dirname(os.path.abspath(__file__));A=D+'/app/';S=open(D+'/index.html').read()
S=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]+>\n','',S)
S=S.replace('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js','three.min.js')
S=S.replace('<meta name="viewport"','''<link rel="stylesheet" href="fonts.css"><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#2a2035"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="TCH Racing">
<meta property="og:title" content="TCH RACING (FOR KAMOTE ONLY)"><meta property="og:description" content="Race scooters on the Transcentral Highway, Cebu. Install it on your phone for free.">
<meta name="viewport"''',1)
S=S.replace('</style></head>','''#ins{color:#fff;background:linear-gradient(#ff4b57,#d51f30);border-radius:12px}
#inst{position:fixed;z-index:4;inset:0;display:grid;place-items:center;padding:16px;background:#0b081099}#inst>div{background:linear-gradient(#2a2035,#120e19);color:#fff;border:1px solid #ffffff24;border-radius:20px;padding:22px;width:min(360px,100%);display:grid;gap:12px;text-align:center}#inst img{width:92px;border-radius:20px;margin:auto}#inst h2{font-size:27px}#inst p,#inst ol{font-weight:700}#inst p,#inst ol{margin:0;text-align:left;line-height:1.5}#inst ol{padding-left:22px}#inst .red{background:linear-gradient(#ff4b57,#d51f30);color:#fff}#inst #inx{background:#ffffff1c;color:#fff}
.ph #inst{padding:8px}.ph #inst>div{width:min(560px,100%);grid-template-columns:84px minmax(0,1fr);gap:6px 18px;padding:14px 18px;max-height:100%;overflow:auto}.ph #inst img{width:84px;grid-row:1/3}.ph #inst h2{text-align:left}.ph #inst button{grid-column:1/-1}
</style></head>''',1)
S=S.replace('<button id="snd">','<button id="ins" hidden>Install</button><button id="snd">',1)
S=S.replace('</body>','''<div id="inst" role="dialog" aria-modal="true" aria-labelledby="inh" hidden><div><img src="icon-192.png" alt=""><h2 id="inh">Add to Home Screen</h2><div id="inm"></div><button id="iny" class="red">Add to Home Screen</button><button id="inx">Play in the browser</button></div></div>
<script>{
const $=i=>document.getElementById(i),ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||/Macintosh/.test(ua)&&navigator.maxTouchPoints>1,phone=ios||/Android/.test(ua),inapp=/FBAN|FBAV|FB_IAB|Messenger|Instagram|TikTok|musical_ly|Line\\//i.test(ua),app=matchMedia('(display-mode:standalone),(display-mode:fullscreen)').matches||navigator.standalone||/TCHApp/.test(ua);let ev=null;
const seen=()=>{try{return localStorage.tchIns}catch{return 1}},open=()=>{$('inm').innerHTML=inapp?`<p>This app's browser can't install games. Open the menu (three dots) and choose <b>${ios?'Open in Safari':'Open in Chrome'}</b>, then try again.</p>`:ios?'<ol><li>Tap the <b>Share</b> button of the browser.</li><li>Choose <b>Add to Home Screen</b>.</li><li>Tap <b>Add</b>.</li></ol>':ev?'<p>It goes on your home screen, opens full screen and works without internet.</p>':'<ol><li>Open the browser menu (three dots).</li><li>Tap <b>Add to Home screen</b>.</li><li>Tap <b>Install</b> or <b>Add</b>.</li></ol>';$('iny').hidden=!ev;$('inx').textContent='Play in the browser';$('inst').hidden=false};
if(!app){$('ins').hidden=!phone;addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;$('ins').hidden=false;if(!$('inst').hidden)open()});addEventListener('appinstalled',()=>{$('ins').hidden=$('inst').hidden=true});if(phone&&!seen())open()}
$('ins').onclick=open;$('inx').onclick=()=>{$('inst').hidden=true;try{localStorage.tchIns=1}catch{}};$('iny').onclick=async()=>{const e=ev;ev=null;$('inst').hidden=true;try{localStorage.tchIns=1}catch{}if(e)await e.prompt()};
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
}</script></body>''',1)
S=re.sub(r'<div class="mb"><dt>Add to Home Screen.*?</div>','',S) # the app page has its own install sheet
assert 'fonts.g' not in S and 'cdnjs' not in S and 'id="inst"' in S and 'id="ins"' in S and 'manifest.web' in S
open(A+'index.html','w').write(S)
json.dump({"name":"TCH RACING (FOR KAMOTE ONLY)","short_name":"TCH Racing","description":"Race scooters on the Transcentral Highway, Cebu.","id":"./","start_url":"./","scope":"./","display":"fullscreen","orientation":"landscape","display_override":["fullscreen","standalone"],"background_color":"#2a2035","theme_color":"#2a2035","categories":["games"],"icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(A+'manifest.webmanifest','w'),indent=1)
F=sorted(f for f in os.listdir(A) if f not in('sw.js','.nojekyll','TCH-Racing.apk'));v=hashlib.sha1(b''.join(open(A+f,'rb').read() for f in F)).hexdigest()[:10]
open(A+'sw.js','w').write("const V='tch-%s',F=%s;\n"%(v,json.dumps(['./']+F))+"""addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('tch-')&&n!==V).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{if(e.request.method==='GET'&&new URL(e.request.url).origin===location.origin)e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
""");open(A+'.nojekyll','w').close();print(v,F)
