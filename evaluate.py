from engine import *
import csv,time,statistics
from rdflib import RDF,OWL,Literal
from owlrl import DeductiveClosure,OWLRL_Semantics
def us(fn,n):
    samples=[]
    for _ in range(n):
        start=time.perf_counter_ns()
        fn()
        samples.append((time.perf_counter_ns()-start)/1000)
    return [round(statistics.median(samples),2),round(sorted(samples)[int(.95*n)],2)]
def closure(g):
    DeductiveClosure(OWLRL_Semantics).expand(g)
    return g
def errors(g):
    return sorted(set(str(e) for e in g.objects(None,Namespace('http://www.daml.org/2002/03/agents/agent-ont#').error)))
def check(g,strict):
    types={s:set(g.objects(s,RDF.type)) for s in g.subjects(RDF.type,OWL.NamedIndividual)}
    issues=[]
    if strict:
        for a,b in g.subject_objects(OWL.disjointWith):
            issues.extend(s for s,t in types.items() if a in t and b in t)
        issues.extend(s for s,t in types.items() if N.Encounter in t and len(set(g.objects(s,N.hasPatient)))!=1)
    return issues
g=closure(graph+Graph())
bad=graph+Graph()
bad.add((N.C01,RDF.type,N.Drug))
bad.add((N.E1,N.hasPatient,N.U2))
bad.add((N.U1,OWL.differentFrom,N.U2))
dirty=closure(bad)
assert not errors(g) and not check(g,True) and len(check(dirty,True))==2
print(errors(dirty)[:2])
queries=[
('Which conditions are airway concepts?','?x a c:Airway'),
('Which check is linked to C01?','c:C01 c:requiresCheck ?x'),
('Which patient has C01?','?x c:hasCondition c:C01'),
('Which check follows for U1?','c:U1 c:patientCheck ?x'),
('Which code maps to C02?','c:C02 c:code ?x'),
('Which symptom is recorded for U1?','c:U1 c:hasSymptom ?x'),
('Which policy supports A1?','c:A1 c:cites ?x'),
('Which concept matches HTN?', '?x c:alias "HTN"')]
expected=['C03 C07 C17 C40','T01','U1','T01','E11.9','sym_headache','P1','C01']
queryrows=[]
for (q,body),want in zip(queries,expected):
    sql='PREFIX c: <https://example.org/clinic/> SELECT DISTINCT ?x WHERE { '+body+' } ORDER BY ?x'
    result=' '.join(str(x[0]).split('/')[-1] for x in g.query(sql))
    assert result==want,result
    queryrows.append([q,sql,result])
json.dump(queryrows,open('queries.json','w'),indent=2)
cases=list(csv.DictReader(open('cases.csv')))
xs=[[c['condition']]+c['flags'].split() for c in cases]
partial=[r for i,r in enumerate(rules) if i>=160 or i//4%4!=0]
rows=[]
for c,x in zip(cases,xs):
    a,b,d=infer(x,False),infer(x),infer(x,base=partial)
    rows.append(dict(case=c,plain=a[0][0],enhanced=b[0][0],partial=d[0][0],trace=b[1],ranked=b[0]))
json.dump(rows,open('results.json','w'),indent=2)
stress=xs[:14]+[['rare'+str(i),'complex'] for i in range(3)]+[['C11','C02','confirmed'] for _ in range(3)]
def batch(ex):
    for x in stress:infer(x,explain=ex)
metrics=dict(cleanErrors=errors(g),dirtyErrors=errors(dirty),bottom=[str(s) for s in g.subjects(OWL.equivalentClass,OWL.Nothing) if s!=OWL.Nothing],
    basic=us(lambda:check(dirty,False),60),strict=us(lambda:check(dirty,True),60),
    query=us(lambda:list(g.query(sql)),30),forward=infer(xs[1])[2],backward=infer(xs[1],goal=cases[1]['expected'])[2],
    noTrace=us(lambda:batch(False),100),trace=us(lambda:batch(True),100),
    gaps=sum(infer(x)[0]==['Manual review'] for x in stress),stress=stress)
for k in ['plain','enhanced','partial']:metrics[k]=sum(r[k]==r['case']['expected'] for r in rows)
assert infer(xs[1],goal=cases[1]['expected'])[0]==infer(xs[1])[0]
assert all(r['trace'] for r in rows)
assert all(not any(y.startswith('Review preferred') for y in r['ranked']) for r in rows if r['enhanced'].startswith('Hold'))
json.dump(metrics,open('metrics.json','w'),indent=2)
print({k:v for k,v in metrics.items() if k not in ('stress','dirtyErrors')})
# Alternate the order to reduce timing bias.
pairs=[[],[]]
for i in range(200):
    for mode in (i%2,1-i%2):
        start=time.perf_counter_ns()
        batch(bool(mode))
        pairs[mode].append((time.perf_counter_ns()-start)/1000)
for name,values in zip(('noTrace','trace'),pairs):
    metrics[name]=[round(statistics.median(values),2),round(sorted(values)[190],2)]
json.dump(metrics,open('metrics.json','w'),indent=2)
print(metrics['noTrace'],metrics['trace'])
