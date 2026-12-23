"""Próximos episodios de TVmaze (90 días), con su plataforma y país, para ver qué datos son fiables."""
import sys, json, datetime as dt
hoy = dt.date.today()
out = []
for e in json.load(open(sys.argv[1])):
    s = (e.get('_embedded') or {}).get('show') or {}
    w, n = s.get('webChannel') or {}, s.get('network') or {}
    try: d = dt.date.fromisoformat(e['airdate'])
    except Exception: continue
    if not hoy <= d <= hoy + dt.timedelta(days=90): continue
    pais = ((w or n).get('country') or {}).get('code')
    out.append(dict(f=e['airdate'], t=e.get('season'), n=e.get('number'), id=s.get('id'), s=s.get('name'), web=w.get('name'),
                    tv=n.get('name'), pais=pais, tipo=s.get('type'), idioma=s.get('language'), g=s.get('genres'), peso=s.get('weight')))
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(out), 'episodios')
