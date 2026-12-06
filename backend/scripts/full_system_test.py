import subprocess,sys,time,httpx,os,signal
base='http://127.0.0.1:8000/api/v1'
proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--port','8000'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(30):
        try:
            if httpx.get(base+'/health',timeout=1).status_code==200: break
        except Exception: time.sleep(.3)
    checks=[]
    def ck(name,fn):
        try: checks.append((name,bool(fn())))
        except Exception as e: checks.append((name,False))
    ck('health',lambda:httpx.get(base+'/health').status_code==200)
    ck('programme catalogue',lambda:len(httpx.get(base+'/programmes').json())>=15)
    r=httpx.post(base+'/auth/register',json={'email':'system@example.com','password':'StrongPass123','full_name':'System Test'})
    if r.status_code==409: r=httpx.post(base+'/auth/login',json={'email':'system@example.com','password':'StrongPass123'})
    token=r.json()['access_token']; h={'Authorization':f'Bearer {token}'}
    ck('auth',lambda: httpx.get(base+'/me',headers=h).status_code==200)
    ck('eligibility',lambda:httpx.post(base+'/eligibility/check',json={'programme_id':1,'percentage':92,'subjects':['Physics','Mathematics']}).status_code==200)
    ck('ai assistant',lambda:httpx.post(base+'/assistant/chat',headers=h,json={'message':'Tell me about engineering','language':'hinglish'}).status_code==200)
    a=httpx.post(base+'/applications',headers=h,json={'programme_id':1,'academic_percentage':92,'subjects':['Physics','Mathematics']}).json(); aid=a['id']
    ck('application',lambda:aid>0); ck('payment demo',lambda:httpx.post(f'{base}/applications/{aid}/payment',headers=h).json()['demo_mode'] is True)
    ck('application list',lambda:httpx.get(base+'/applications/me',headers=h).status_code==200)
    ck('document upload',lambda:httpx.post(f'{base}/applications/{aid}/documents',headers=h,files={'file':('doc.txt',b'demo')}).status_code==200)
    passed=sum(v for _,v in checks); print(f'{passed}/{len(checks)} checks passed')
    [print(('PASS' if v else 'FAIL'),n) for n,v in checks]
    sys.exit(0 if passed==len(checks) else 1)
finally: proc.terminate(); proc.wait(timeout=5)
