"""Build index.html: inject stars.json into template.html."""
import json,datetime
d=json.load(open('stars.json'))
keep=['full_name','html_url','description','language','topics','stargazers_count','updated_at','summary','group','category']
data=json.dumps([{k:r.get(k) for k in keep} for r in d],ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
t=open('template.html').read().replace('/*DATA*/[]',data).replace('/*GEN*/',datetime.date.today().isoformat())
open('index.html','w').write(t);print('ok',len(t))
