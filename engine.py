"""Educational workflow simulator. Only use synthetic cases."""
import json,sys
from rdflib import Graph,Namespace
N=Namespace('https://example.org/clinic/')
graph=Graph().parse('clinic.ttl')
aliases={str(v):str(k).split('/')[-1] for k,v in graph.subject_objects(N.alias)}
rules=json.load(open('rules.json'))
def key(r):return (r['priority'],len(r['needs']),r['revision'])
def infer(case,enhanced=True,base=rules,explain=True,goal=None):
    facts={aliases.get(f,f) if enhanced else f for f in case}
    fired={}
    checks=0
    def fire(r):
        facts.add(r['out'])
        fired[r['id']]=r
    def prove(target,path):
        nonlocal checks
        if target in facts:return True
        if target in path:return False
        for r in base:
            if r['out']!=target:continue
            checks+=1
            if all(prove(f,path|{target}) for f in r['needs']):
                fire(r)
                return True
        return False
    if goal:prove(goal,set())
    else:
        while True:
            n=len(fired)
            for r in base:
                if r['id'] in fired:continue
                checks+=1
                if all(x in facts for x in r['needs']):fire(r)
            if n==len(fired):break
    ranked=sorted(fired.values(),key=key,reverse=True)
    outputs=[r['out'] for r in ranked if not r['out'].startswith('review:')]
    if any(x.startswith('Hold ') for x in outputs):
        outputs=[x for x in outputs if not x.startswith('Review preferred')]
    trace=[f"{r['id']} ({r['source']}): "+' + '.join(r['needs'])+' -> '+r['out'] for r in fired.values()] if explain else []
    return outputs or ['Manual review'],trace,checks
if __name__=='__main__':
    print(json.dumps(infer(sys.argv[1:]),indent=2))
