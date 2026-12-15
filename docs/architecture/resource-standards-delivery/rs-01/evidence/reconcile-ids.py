import yaml,json,sys,re
base=json.load(open('docs/architecture/resource-standards-delivery/rs-01/evidence/baseline-main-b6adbd2-requirements.json'))
out=[];bad=0
for s,b in base.items():
    d=yaml.safe_load(open(f'architecture/standards/{s}.yaml'))
    assert d['version']==2,(s,d['version'])
    new={r['id']:r for r in d['requirements']}
    # aliases: REQ ids can be kept as their own ids or in replaces
    present=set(new)
    for r in d['requirements']:
        for a in r.get('replaces') or []: present.add(a)
    missing=[r['id'] for r in b['rows'] if r['id'] not in present]
    # alias preservation
    miss_alias=[]
    allrep=set()
    for r in d['requirements']:
        allrep|=set(r.get('replaces') or [])
    for r in b['rows']:
        for a in r.get('replaces') or []:
            if a not in allrep and a not in present: miss_alias.append((r['id'],a))
    # exception preserved where base had unless/exception
    lost_exc=[r['id'] for r in b['rows'] if (r.get('unless') or r.get('exception')) and r['id'] in new and not new[r['id']].get('exception')]
    # level downgrade
    down=[r['id'] for r in b['rows'] if r.get('level')=='must' and r['id'] in new and new[r['id']].get('level')!='must']
    added=sorted(set(new)-{r['id'] for r in b['rows']})
    print(f"{s}: baseline {len(b['rows'])} -> now {len(new)} rows; missing IDs {missing}; missing aliases {miss_alias}; lost exception {lost_exc}; must downgraded {down}; added {added}")
    bad+=len(missing)+len(miss_alias)+len(lost_exc)+len(down)
print('PROBLEMS',bad)
