"""Seed demo data (JSM orgs, customers) - needs JIRA_EMAIL, JIRA_API_TOKEN, JIRA_SITE env vars."""
import os
A=os.environ['JIRA_EMAIL']+':'+os.environ['JIRA_API_TOKEN']; B=os.environ['JIRA_SITE'].rstrip('/')
import json, random, base64, urllib.request, urllib.error, sys
H={'Authorization':'Basic '+base64.b64encode(A.encode()).decode(),'Content-Type':'application/json','Accept':'application/json'}
def call(m,p,d=None,extra=None):
    h=dict(H); h.update(extra or {})
    r=urllib.request.Request(B+p,data=json.dumps(d).encode() if d is not None else None,headers=h,method=m)
    try:
        with urllib.request.urlopen(r) as x:
            t=x.read().decode(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        print('ERR',m,p,e.code,e.read().decode()[:300]); return None
random.seed(7)
orgs={"Engineering":10005,"Finance":10006,"Sales":10007,"Human Resources":10008,"Marketing":10009}
people={
"Engineering":["Lukas Meier","Priya Nair","Tom Becker","Sofia Marino","Daniel Cho","Elena Petrova"],
"Finance":["Marta Kowalski","James Whitfield","Aisha Rahman"],
"Sales":["Carlos Mendes","Hannah Fischer","Oliver Grant","Mia Rossi"],
"Human Resources":["Laura Bianchi","Noah Schmid"],
"Marketing":["Emma Larsen","Yusuf Demir","Chloe Martin"]}
orgid={}
existing={o['name']:o['id'] for o in (call('GET','/rest/servicedeskapi/organization?limit=100') or {}).get('values',[])}
for o in orgs:
    orgid[o]=existing.get(o) or call('POST','/rest/servicedeskapi/organization',{"name":o})['id']
    call('POST','/rest/servicedeskapi/servicedesk/1/organization',{"organizationId":int(orgid[o])})
cust={}
for o,ps in people.items():
    for n in ps:
        em="taxus91+%s@gmail.com"%n.lower().replace(' ','.')
        c=call('POST','/rest/servicedeskapi/customer',{"displayName":n,"email":em})
        if c: cust[n]=(c['accountId'],o)
        if c: call('POST','/rest/servicedeskapi/organization/%s/user'%orgid[o],{"accountIds":[c['accountId']]})
call('POST','/rest/servicedeskapi/servicedesk/1/customer',{"accountIds":[v[0] for v in cust.values()]})
json.dump({"cust":cust,"orgid":orgid},open('state.json','w'))
print(len(cust),'customers')
