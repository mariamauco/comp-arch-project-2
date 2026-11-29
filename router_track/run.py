import csv,json
from simulator import run_router
from policies import round_robin,least_backlog,student_router
rows=[]
for trace in ('balanced','hot_prefix','bursty'):
    with open(f'{trace}.json', encoding='utf8') as f: jobs=json.load(f)
    for name,fn in [('round_robin',round_robin),('least_backlog',least_backlog),('student',student_router)]:
        row={'trace':trace,'policy':name,**run_router(jobs,fn)}
        rows.append(row)
        print(trace,name,row['p95_ttft_ms'],row['prefix_hit_rate'])
with open('router_results.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader();w.writerows(rows)
print('Wrote router_results.csv')
