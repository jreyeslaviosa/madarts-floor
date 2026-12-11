import base64,re,sys
src,out=sys.argv[1],sys.argv[2]
t=open(src).read()
t=re.sub(r'<link rel="preconnect"[^>]*>\n?','',t)
t=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?','',t)
ff=''.join("@font-face{font-family:'Archivo';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2');}\n"%(w,base64.b64encode(open('/tmp/fs/package/files/archivo-latin-%d-normal.woff2'%w,'rb').read()).decode()) for w in (300,400,500,600))
t=t.replace('<style>','<style>\n'+ff,1)
js=open('/tmp/three/package/build/three.min.js').read()
t=t.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>','<script>'+js+'</script>')
assert 'cdnjs' not in t and 'googleapis' not in t
open(out,'w').write(t)
