from seed_customers_lib import *
random.seed(11)
st=json.load(open('state.json')); cust=st['cust']
lvl={"Engineering":"10005","Finance":"10006","Sales":"10007","Human Resources":"10008","Marketing":"10009"}
T=[ # (summary, description, rtype, priority, orgs)
("Cannot connect to VPN from home","GlobalProtect fails with 'gateway unreachable' since this morning. Tried restarting the laptop.",1,"High",None),
("Request for Jira Software license","Please add me to the Jira Software product access group, I joined the new project team.",1,"Medium",None),
("Slack notifications not arriving on mobile","I stopped receiving push notifications on my iPhone after the latest app update.",1,"Low",None),
("Laptop battery drains within 2 hours","MacBook Pro 14 (2022) battery health at 71%. Requesting replacement.",1,"Medium",None),
("Password reset for Okta account","Locked out after too many attempts, MFA device was replaced.",1,"High",None),
("Access to the Confluence space 'Company Handbook'","Need edit rights to update onboarding pages.",1,"Low",None),
("Zoom license upgrade to Pro","Hosting webinars with up to 300 attendees and need the Webinar add-on.",1,"Medium",None),
("Microsoft 365: Outlook keeps asking for password","Outlook on Windows prompts for credentials every few minutes.",1,"High",None),
("Request new monitor and docking station","Moving to a hybrid setup, need a 27\" monitor and USB-C dock for the home office.",1,"Low",None),
("Google Workspace shared drive access","Please grant me access to the shared drive 'Q1 Planning'.",1,"Medium",None),
("Printer on 2nd floor is offline","HP LaserJet 2F-East shows offline for everyone on the floor.",1,"Medium",None),
("Phishing email received","Received a suspicious email pretending to be from the CEO asking for gift cards. Forwarded to security@.",1,"High",None),
("How do I set up GitHub SSO?","Do I need to log in with Okta to access the company GitHub organization?",2,"Low",None),
("Where can I find the IT onboarding checklist?","New hire starting next Monday, looking for the checklist for equipment and accounts.",2,"Lowest",None),
("Is Salesforce included in my Okta dashboard?","I cannot see the Salesforce tile. Is that expected for my role?",2,"Low",None),
("Can I use my personal phone for MFA?","Policy question: is Okta Verify on a personal phone allowed?",2,"Low",None),
("Request: access to AWS sandbox account","Need read/write on the sandbox account to test the new deployment pipeline.",1,"Medium",["Engineering"]),
("CI pipeline failing with out-of-disk-space on runners","Jenkins agents build-04 and build-05 are failing with 'No space left on device'.",1,"Highest",["Engineering"]),
("Docker Desktop license renewal","Team of 8 needs Docker Business seats renewed before end of month.",1,"Medium",["Engineering"]),
("Request for IntelliJ IDEA Ultimate licenses","Three new backend developers need licenses.",1,"Low",["Engineering"]),
("Staging database is slow","Queries on staging Postgres take 10x longer than yesterday.",1,"High",["Engineering"]),
("Datadog dashboard access","Need viewer access to production dashboards for on-call rotation.",1,"Medium",["Engineering"]),
("SonarQube scan blocked by firewall","Outbound connection to scanner cloud blocked from the build subnet.",1,"Medium",["Engineering"]),
("Expense tool (Expensify) approval workflow broken","Approvals are not routed to my manager anymore.",1,"High",["Finance"]),
("Need access to NetSuite reports","Month-end close requires the General Ledger report folder.",1,"High",["Finance"]),
("Excel macro crashes after Office update","Our reconciliation workbook crashes on open since the latest update.",1,"Medium",["Finance"]),
("Request: DocuSign envelope credits","We are running low on DocuSign credits for vendor contracts.",1,"Low",["Finance"]),
("Salesforce: cannot edit opportunity close date","Field is read-only for me since yesterday's release.",1,"High",["Sales"]),
("Request for HubSpot license for new SDR","New SDR starts Monday and needs a seat.",1,"Medium",["Sales"]),
("Laptop replacement for sales demo","Demo laptop fans are very loud and it overheats while sharing screen.",1,"Medium",["Sales"]),
("Gong recordings not syncing","Calls from last week are missing in Gong.",1,"Low",["Sales"]),
("Zoom Phone: caller ID shows wrong number","Customers see the main office number instead of my direct line.",1,"Medium",["Sales"]),
("BambooHR: cannot see team vacation calendar","Calendar page is empty for my team.",1,"Medium",["Human Resources"]),
("Onboarding: prepare accounts for 4 new hires","Start date 2nd of next month: Okta, Google Workspace, Slack, Jira, laptop.",1,"High",["Human Resources"]),
("Offboarding: revoke access for departing employee","Last day is Friday. Disable all accounts and collect the laptop.",1,"High",["Human Resources"]),
("Confidential HR share permissions review","Please review who has access to the HR shared folder.",1,"Medium",["Human Resources"]),
("Adobe Creative Cloud license for designer","Need Photoshop and Illustrator seats for the contractor.",1,"Medium",["Marketing"]),
("Canva Teams: add 3 users","Add Chloe's new interns to Canva Teams.",1,"Low",["Marketing"]),
("Mailchimp login not working with SSO","SSO redirect loops back to the login page.",1,"Medium",["Marketing"]),
("WordPress admin access for website update","Need editor rights to publish the new landing page.",1,"Medium",["Marketing"]),
("Google Analytics 4 property access","Need Editor access to the main website property.",1,"Low",["Marketing"]),
]
n=0
names=list(cust.items())
resolved=[]
for s,d,rt,pr,orgs in T:
    pool=[(k,v) for k,v in names if (orgs is None or v[1] in orgs)]
    for _ in range(2 if orgs is None else 1):
        k,(acc,org)=random.choice(pool)
        r=call('POST','/rest/servicedeskapi/request',{"serviceDeskId":"1","requestTypeId":str(rt),"raiseOnBehalfOf":acc,"requestFieldValues":{"summary":s,"description":d}})
        if not r: continue
        key=r['issueKey']
        call('PUT','/rest/api/3/issue/%s'%key,{"fields":{"security":{"id":lvl[org]}}})
        call('PUT','/rest/api/3/issue/%s'%key,{"fields":{"priority":{"name":pr}}})
        n+=1; resolved.append(key)
print(n,'tickets')
# transitions: resolve ~40%
random.shuffle(resolved)
for key in resolved[:len(resolved)*4//10]:
    tr=call('GET','/rest/api/3/issue/%s/transitions'%key) or {}
    names_=[(t['name'],t['id']) for t in tr.get('transitions',[])]
    pick=None
    for want in ('Resolve this issue','Done','Resolve','Close'):
        for nm,i in names_:
            if nm==want: pick=i
    if not pick and names_: pick=names_[-1][1]
    if pick: call('POST','/rest/api/3/issue/%s/transitions'%key,{"transition":{"id":pick}})
for key in resolved[len(resolved)*4//10:len(resolved)*6//10]:
    tr=call('GET','/rest/api/3/issue/%s/transitions'%key) or {}
    for t in tr.get('transitions',[]):
        if 'progress' in t['name'].lower() or 'start' in t['name'].lower():
            call('POST','/rest/api/3/issue/%s/transitions'%key,{"transition":{"id":t['id']}}); break
print('done')
