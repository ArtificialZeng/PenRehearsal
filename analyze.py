"""Independently summarize paired binary results. Standard library only."""
import csv, json, math, pathlib, statistics
ROOT=pathlib.Path(__file__).resolve().parent
def read(file,first,n):
    with file.open() as f:rows=list(csv.DictReader(f))
    assert [int(r['seed']) for r in rows]==list(range(first,first+n))
    assert all(r['passed'] in ('0','1') and math.isfinite(float(r['turns'])) and
               (not int(r['passed']) or float(r['turns'])>=10) for r in rows)
    return rows

def compare(n,first):
    a,b=[read(ROOT/'raw'/f'{policy}{n}.csv',first,n) for policy in ('base','ours')]
    return [dict(seed=int(x['seed']),original=int(x['passed']),challenger=int(y['passed']),
                 original_turns=float(x['turns']),challenger_turns=float(y['turns']))
            for x,y in zip(a,b)]
def summarize(data):
    n=len(data)
    a=sum(r['original'] for r in data)
    b=sum(r['challenger'] for r in data)
    plus=[r['seed'] for r in data if r['challenger']>r['original']]
    minus=[r['seed'] for r in data if r['challenger']<r['original']]
    k=len(plus)+len(minus)
    p=min(1.,2*sum(math.comb(k,i) for i in range(min(len(plus),len(minus))+1))/2**k)
    return dict(n=n,original=a,challenger=b,original_pct=a*100/n,challenger_pct=b*100/n,
        difference_pp=(b-a)*100/n,relative_failure_reduction=(b-a)/(n-a) if a<n else None,
        rescues=len(plus),losses=len(minus),both_pass=a-len(minus),both_fail=n-a-len(plus),
        p_exact_two_sided=p,median_success_turns=[statistics.median(
            r[f'{j}_turns'] for r in data if r[j]) for j in ('original','challenger')],
        rescued_seeds=plus,lost_seeds=minus)
if __name__=='__main__':
    public=compare(128,845230)
    extra=compare(256,179201)
    for_all=public+extra
    summary={k:summarize(x) for k,x in [('public',public),('extra',extra),('combined_exploratory',for_all)]}
    for k,s in summary.items():
        print(k,s['original'],s['challenger'],s['rescues'],s['losses'],round(s['p_exact_two_sided'],6))
    (ROOT/'report.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (ROOT/'paired.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(for_all[0]))
        writer.writeheader()
        writer.writerows(for_all)
