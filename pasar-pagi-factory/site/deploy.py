import json,subprocess,os,gzip,base64
src=open(os.path.expanduser("~/workspace/game-asset-factory/site/worker.js"),"rb").read()
b64=base64.b64encode(gzip.compress(src,9)).decode()
code=("async () => {\n const bin=Uint8Array.from(atob('"+b64+"'),c=>c.charCodeAt(0));\n"
" const src=await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text();\n"
" const form=new FormData();\n"
" form.append('metadata',new Blob([JSON.stringify({main_module:'worker.js',compatibility_date:'2025-01-01'})],{type:'application/json'}));\n"
" form.append('worker.js',new Blob([src],{type:'application/javascript+module'}),'worker.js');\n"
" const up=await cloudflare.request({method:'PUT',path:`/accounts/${accountId}/workers/scripts/pasarpagi`,body:form});\n"
" const sub=await cloudflare.request({method:'POST',path:`/accounts/${accountId}/workers/scripts/pasarpagi/subdomain`,body:{enabled:true}});\n"
" return {uploaded:up.success,bytes:src.length,subdomain_enabled:sub.success};\n}")
out=subprocess.run(["/opt/hatch/bin/cloudflare","execute","--arguments-json",json.dumps({"code":code})],capture_output=True,text=True,timeout=300)
print(out.stdout[-3000:]);print(out.stderr[-1000:])
