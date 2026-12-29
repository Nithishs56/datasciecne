"""Generate the synthetic RDF graph and production rules."""
from rdflib import Graph,Namespace,Literal,BNode,RDF,RDFS,OWL,XSD
from rdflib.collection import Collection
import json
N=Namespace('https://example.org/clinic/')
g=Graph()
g.bind('c',N)
def add(a,b,c):g.add((a,b,c))
groups={'Concept':'Condition Drug Symptom Investigation Characteristic Recommendation Patient Encounter Source',
'Condition':'Cardiac Endocrine Airway Mental Renal Skin Digestive Neurologic OtherCondition',
'Drug':'CardiovascularDrug DiabetesDrug AirwayDrug MoodDrug LipidOrClotDrug PainOrNeuroDrug Antibiotic OtherDrug',
'Investigation':'LabTest Imaging Assessment','Characteristic':'Allergy RiskFlag Preference AgeGroup',
'Recommendation':'Review Referral Hold Confirmation','Source':'Policy Guideline'}
for p,children in groups.items():
    add(N[p],RDF.type,OWL.Class)
    for c in children.split():
        add(N[c],RDF.type,OWL.Class)
        add(N[c],RDFS.subClassOf,N[p])
for p in 'hasCondition hasSymptom takesDrug allergicTo requiresCheck hasPatient hasEncounter hasRisk hasPreference suggests cites hasRecommendation hasInvestigation hasCharacteristic hasFinding refersTo blocks prefers hasAlternative hasSource replaces interactsWith hasComorbidity reviewedBy patientCheck'.split():
    add(N[p],RDF.type,OWL.ObjectProperty)
for p in 'code alias age version paragraph date priority status severity unit value frequency route dose note'.split():
    add(N[p],RDF.type,OWL.DatatypeProperty)
add(N.Condition,OWL.disjointWith,N.Drug)
add(N.Symptom,OWL.disjointWith,N.Investigation)
r=BNode()
add(N.Encounter,RDFS.subClassOf,r)
add(r,RDF.type,OWL.Restriction)
add(r,OWL.onProperty,N.hasPatient)
add(r,OWL.cardinality,Literal(1,datatype=XSD.nonNegativeInteger))
b=BNode()
Collection(g,b,[N.hasCondition,N.requiresCheck])
add(N.patientCheck,OWL.propertyChainAxiom,b)
def node(k,t,l):
    add(N[k],RDF.type,OWL.NamedIndividual)
    add(N[k],RDF.type,N[t])
    add(N[k],RDFS.label,Literal(l))
rules=[]
def rule(needs,out,rank,src):
    rules.append(dict(id='R%03d'%(len(rules)+1),needs=needs,out=out,priority=rank,revision=1,source=src))
for i,s in enumerate(open('concepts.txt'),1):
    a=s.strip().split('|')
    c='C%02d'%i
    t='T%02d'%i
    cat=next((k for k,v in dict(Cardiac=[1,22,23,24],Endocrine=[2,5,39],Airway=[3,7,17,40],Mental=[4,15,16],Renal=[11,34],Skin=[18,19,20],Digestive=[8,35,36,37],Neurologic=[9,25,26,27]).items() if i in v),'OtherCondition')
    node(c,cat,a[0])
    node(t,'Assessment',a[1])
    add(N[c],N.requiresCheck,N[t])
    if len(a)>2:
        add(N[c],N.alias,Literal(a[2]))
        add(N[c],N.code,Literal(a[3]))
    rule([c,'suspected'],'Verify '+a[1],50,'P1')
    rule([c,'confirmed'],'review:'+c,10,'P2')
    rule(['review:'+c,'eligible','preferred'],'Review preferred plan for '+a[0],40,'P2')
    rule([c,'complex'],'Refer for '+a[0]+' review',80,'P3')
for i,line in enumerate(open('drugs.txt')):
    for d in line.split():
        node(d,groups['Drug'].split()[i],d)
        rule(['candidate:'+d,'allergy:'+d],'Hold '+d,100,'P4')
for s in 'cough wheeze fatigue dizziness headache nausea thirst fever palpitations breathlessness insomnia tremor rash itching reflux pain swelling weakness dysuria diarrhoea constipation vertigo hoarseness tinnitus sneezing cramps vomiting bloating chills numbness tingling confusion syncope anxiety snoring heartburn bruising photophobia stiffness malaise jaundice haematuria nocturia polyuria dysphagia anorexia sweating flushing earache hiccups'.split():
    node('sym_'+s,'Symptom',s)
for s in 'complex preferred eligible suspected confirmed'.split():node(s,'Characteristic',s)
for i,(tag,label) in enumerate([('Confirmation','Check supporting evidence'),('Review','Review preferred option'),('Referral','Escalate complex case'),('Hold','Suspend conflicting candidate')],1):
    node('A'+str(i),tag,label)
    node('P'+str(i),'Policy','Synthetic policy '+str(i))
    add(N['A'+str(i)],N.cites,N['P'+str(i)])
node('E1','Encounter','Visit 1')
node('U1','Patient','Synthetic adult')
add(N.E1,N.hasPatient,N.U1)
add(N.U1,N.hasCondition,N.C01)
add(N.U1,N.hasSymptom,N.sym_headache)
add(N.C01,N.suggests,N.A1)
g.serialize('clinic.ttl',format='turtle')
json.dump(rules,open('rules.json','w'),indent=2)
print(len(g),*[len(set(g.subjects(RDF.type,k))) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual)])
