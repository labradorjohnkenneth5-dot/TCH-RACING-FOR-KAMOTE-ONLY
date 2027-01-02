# makes the installable phone app in app/ from index.html
import re,os,json,hashlib,shutil,subprocess
D=os.path.dirname(os.path.abspath(__file__));A=D+'/app/' if os.path.isdir(D+'/app') else os.path.dirname(D)+'/' # in the repository the site is the folder above
S=open(D+'/index.html').read()
if os.path.isdir(D+'/music'):shutil.copytree(D+'/music',A+'music',dirs_exist_ok=True);shutil.copy(D+'/logo.webp',A)
shutil.copy(D+'/banner.webp',A) # the pop-up banner
for _i in '01':shutil.copy(D+f'/oil{_i}.webp',A)
shutil.copy(D+'/world.bin',A) # open world: roads and hills
shutil.copy(D+'/peerjs.min.js',A) # friends rooms (PeerJS, MIT licence)
S=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]+>\n','',S)
S=S.replace('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js','three.min.js')
S=S.replace('<meta name="viewport"','''<style>FONTS_</style><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#2a2035"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="TCH Racing">
<meta property="og:image" content="https://labradorjohnkenneth5-dot.github.io/TCH-RACING-FOR-KAMOTE-ONLY/share.jpg"><meta property="og:title" content="TCH RACING (FOR KAMOTE ONLY)"><meta property="og:description" content="Race scooters on the Transcentral Highway, Cebu. Install it on your phone for free.">
<meta name="viewport"''',1)
S=S.replace('<button id="snd">','<button id="ins" hidden>Add to phone</button><button id="snd">',1)
S=S.replace('</body>',open(D+'/tutorial.html').read()+'</body>',1) # how to add it to the home screen
S=re.sub(r'<div class="mb"><dt>Add to Home Screen.*?</div>','',S) # the app page has its own install sheet
assert 'fonts.g' not in S and 'cdnjs' not in S and 'id="tut"' in S and 'id="ins"' in S and 'manifest.web' in S
S=S.replace('FONTS_',re.sub(r'\s+',' ',open(A+'fonts.css').read())) # in the page itself, so a slow font file cannot leave a blank screen
S=re.sub(r'(?<![-\w])inset:0(?=[;}])','top:0;right:0;bottom:0;left:0',S) # older phones do not know inset
# older phones also do not know the newest JavaScript: rewrite it for them (needs node and npm)
def old(m):
    if len(m[2])<20:return m[0]
    o=subprocess.run(['npx','--yes','esbuild@0.24.2','--target=es2018,safari12,chrome70','--charset=utf8','--supported:template-literal=true'],input=m[2],capture_output=True,text=True,check=True,cwd=os.environ.get('ESB',D)).stdout
    assert '</script' not in o and '?.(' not in o
    return m[1]+o+'</script>'
S=re.sub(r'(<script>)(.*?)</script>',old,S,flags=re.S)
open(A+'index.html','w').write(S)
open(A+'404.html','w').write('<!DOCTYPE html><meta charset="utf-8"><title>TCH Racing</title><script>location.replace("/TCH-RACING-FOR-KAMOTE-ONLY/")</script><a href="/TCH-RACING-FOR-KAMOTE-ONLY/">Open TCH Racing</a>')
json.dump({"name":"TCH RACING (FOR KAMOTE ONLY)","short_name":"TCH Racing","description":"Race scooters on the Transcentral Highway, Cebu.","id":"./","start_url":"./","scope":"./","display":"fullscreen","orientation":"landscape","display_override":["fullscreen","standalone"],"background_color":"#2a2035","theme_color":"#2a2035","categories":["games"],"icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(A+'manifest.webmanifest','w'),indent=1)
F=sorted(f for f in os.listdir(A) if re.search(r'\.(woff2|css|png|webp|html|webmanifest|js|bin)$',f) and f not in('sw.js','404.html'));v=hashlib.sha1(b''.join(open(A+f,'rb').read() for f in F)).hexdigest()[:10]
MU=sorted('music/'+f for f in os.listdir(A+'music'));mv=hashlib.sha1(b''.join(open(A+f,'rb').read() for f in MU)).hexdigest()[:10]
open(A+'sw.js','w').write("const V='tch-%s',F=%s,M=%s,VM='tch-music-%s';\n"%(v,json.dumps(['./']+F),json.dumps(MU),mv)+"""addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('tch-')&&n!==V&&n!==VM).map(n=>caches.delete(n)))).then(()=>clients.claim())));
// the music is saved after the game itself, so the first visit is not held up; every start checks for anything missing
let busy;const music=()=>busy||(busy=caches.open(VM).then(async c=>{for(const f of M)if(!await c.match(f))await c.add(f)}).catch(()=>{}).then(()=>{busy=null}));addEventListener('message',e=>e.waitUntil(music()));
// the page itself: newest version first, the saved one when the signal is bad. Everything else: saved copy first
const page=async e=>{const s=await caches.match('index.html');try{const n=fetch(e.request,{cache:'no-cache'}),r=await(s?Promise.race([n,new Promise((_,no)=>setTimeout(no,3500))]):n);if(r.ok||!s)return r}catch(x){if(!s)throw x}return s};
addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;e.respondWith(q.mode==='navigate'?page(e):caches.match(q,{ignoreSearch:true}).then(r=>r||fetch(q)))});
""");open(A+'.nojekyll','w').close();print(v,F)
