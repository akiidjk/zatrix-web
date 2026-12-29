"""Keeps some sample people online while pictures are taken. Runs for four minutes."""
import json,time,urllib.request
for _ in range(60):
    for u in ['mira','priya','tomas','yuki']:
        for h in ['example.org']:
            b={'presence':'online'}
            if u=='mira': b['status_msg']='At the dome until late'
            r=urllib.request.Request(f'http://127.0.0.1:18008/_matrix/client/v3/presence/%40{u}%3A{h}/status?user_id=%40{u}%3A{h}',method='PUT',data=json.dumps(b).encode(),headers={'Authorization':'Bearer seed-as-token-local','Content-Type':'application/json'})
            try: urllib.request.urlopen(r)
            except Exception as e: print(e)
    time.sleep(4)
