import json,urllib.request,os
tok=os.environ.get('GITHUB_TOKEN')
out=[];p=1
while True:
    rq=urllib.request.Request(f'https://api.github.com/users/wowmarcomei/starred?per_page=100&page={p}')
    if tok: rq.add_header('Authorization','Bearer '+tok)
    b=json.load(urllib.request.urlopen(rq))
    if not b:break
    out+=b;p+=1
json.dump(out,open('/tmp/fresh.json','w'))
old={r['full_name'] for r in json.load(open('stars.json'))}
new={r['full_name'] for r in out}
print(len(out),'added',sorted(new-old),'removed',sorted(old-new))
