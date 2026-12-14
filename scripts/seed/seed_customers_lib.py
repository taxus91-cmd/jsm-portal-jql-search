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
