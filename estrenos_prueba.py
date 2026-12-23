"""Estrenos reales para ¿Qué veo TV? a partir de TVmaze (CC BY-SA 4.0): solo primeros episodios de temporada
en plataformas que existen en España, con la fecha en hora española y el título español si TVmaze lo tiene."""
import sys, json, time, urllib.request, datetime as dt
from zoneinfo import ZoneInfo
ES = ZoneInfo('Europe/Madrid')
PLAT = {'Netflix': 'Netflix', 'Prime Video': 'Prime Video', 'Disney+': 'Disney+', 'HBO Max': 'HBO Max', 'Apple TV': 'Apple TV+',
        'SkyShowtime': 'SkyShowtime', 'Movistar Plus+': 'Movistar Plus+', 'Filmin': 'Filmin'}
TIPO = {'Scripted': 'Serie', 'Animation': 'Animación', 'Documentary': 'Documental'}
UA = {'User-Agent': 'QueVeoTV-prueba (github.com/angelmm75-dev/QUEVEO1)'}
def titulo_es(i):
    for intento in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f'https://api.tvmaze.com/shows/{i}/akas', headers=UA), timeout=20)
            return next((a['name'] for a in json.load(r) if (a.get('country') or {}).get('code') == 'ES'), None)
        except Exception as e:
            print('reintento', i, e); time.sleep(6)
hoy = dt.datetime.now(ES).date()
out = []
for e in json.load(open(sys.argv[1])):
    s = (e.get('_embedded') or {}).get('show') or {}
    w = s.get('webChannel') or {}
    pais = (w.get('country') or {}).get('code')
    if e.get('number') != 1 or w.get('name') not in PLAT or pais not in (None, 'ES') or s.get('type') not in TIPO: continue
    if (s.get('weight') or 0) < 80: continue   # poco conocidos: es donde más fallan los datos
    if not e.get('airstamp'): continue
    f = dt.datetime.fromisoformat(e['airstamp'].replace('Z', '+00:00')).astimezone(ES).date()
    if not hoy <= f <= hoy + dt.timedelta(days=60): continue
    te = titulo_es(s['id']); time.sleep(.6)
    out.append(dict(t=te or s['name'], orig=s['name'], es=bool(te), p=PLAT[w['name']], f=f.isoformat(), usa=e['airdate'],
                    temp=e['season'], g=TIPO[s['type']], url=s.get('url')))
out.sort(key=lambda x: (x['f'], x['t']))
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(out), 'estrenos')
