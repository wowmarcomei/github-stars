import json,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
s=json.load(open('stars.json'))
def get(r):
    fn='readme/'+r['full_name'].replace('/','__')+'.md'
    if os.path.exists(fn): return 1
    for n in ['README.md','readme.md','Readme.md','README.rst','README','README_EN.md','README.en.md','README_CN.md','README.zh-CN.md']:
        try:
            t=urllib.request.urlopen(f"https://raw.githubusercontent.com/{r['full_name']}/HEAD/{n}",timeout=20).read()
            open(fn,'wb').write(t);return 1
        except Exception: pass
    return 0
with ThreadPoolExecutor(24) as ex: res=list(ex.map(get,s))
print(sum(res),len(s))
