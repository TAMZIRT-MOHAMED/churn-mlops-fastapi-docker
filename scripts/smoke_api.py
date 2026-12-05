import json,sys,time,urllib.request
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000'
for i in range(60):
    try:
        with urllib.request.urlopen(base+'/health',timeout=3) as r:
            if json.load(r)['status']=='ok': break
    except OSError: pass
    time.sleep(1)
else: raise SystemExit('API non disponible après attente.')
client={'anciennete_mois':1,'contrat':'Mensuel','forfait':'Postpaye','region':'Nord','charges_mensuelles':500,'data_go_mois':10,'nb_appels_service_client':5}
req=urllib.request.Request(base+'/predict',data=json.dumps(client).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=10) as r: result=json.load(r)
assert 0<=result['probabilite']<=1 and result['classe']==1 and result['version_modele']
print(json.dumps(result,indent=2))
