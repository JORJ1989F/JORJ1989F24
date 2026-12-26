import sys; sys.path.insert(0,'/home/claude/_al/tools'); import same, concurrent.futures as cf
jobs=[{'m':m} for m in('m2','m3','m7','m9')]+[{'m':'mars','map':'mars2'}]
def r(w): return same.run(w,jobs,120)
with cf.ThreadPoolExecutor(2) as ex: a,a2=[f.result() for f in(ex.submit(r,'orig'),ex.submit(r,'orig'))]
with cf.ThreadPoolExecutor(2) as ex: b,b2=[f.result() for f in(ex.submit(r,'beta'),ex.submit(r,'beta'))]
for i,x in enumerate(a): print(x['k'],'orig=orig',x['row']==a2[i]['row'],'beta=beta',b[i]['row']==b2[i]['row'],'orig=beta',x['row']==b[i]['row'],b[i]['row']==a2[i]['row'])
