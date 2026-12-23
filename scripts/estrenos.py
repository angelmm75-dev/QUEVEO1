#!/usr/bin/env python3
"""Próximos estrenos reales para ¿Qué veo TV?, a partir de TVmaze (https://www.tvmaze.com, licencia CC BY-SA 4.0).

Uso: python3 estrenos.py full.json estrenos.json
Solo primeros episodios de temporada, en plataformas que existen en España y de los próximos 60 días.
La fecha va en hora española. Los títulos en español y las fechas corregidas a mano están en estrenos-ajustes.json.
"""
import sys, json, os, datetime as dt
from zoneinfo import ZoneInfo

ES = ZoneInfo('Europe/Madrid')
PLAT = {'Netflix': 'Netflix', 'Prime Video': 'Prime Video', 'Disney+': 'Disney+', 'HBO Max': 'HBO Max', 'Apple TV': 'Apple TV+',
        'SkyShowtime': 'SkyShowtime', 'Movistar Plus+': 'Movistar Plus+', 'Filmin': 'Filmin'}
TIPO = {'Scripted': 'Serie', 'Animation': 'Serie de animación', 'Documentary': 'Documental'}
DIAS, MINIMO = 60, 5

def main(src, dst):
    aj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'estrenos-ajustes.json'), encoding='utf-8'))
    ahora = dt.datetime.now(ES)
    hoy, out = ahora.date(), {}
    for e in json.load(open(src, encoding='utf-8')):
        s = (e.get('_embedded') or {}).get('show') or {}
        w = s.get('webChannel') or {}
        if e.get('number') != 1 or w.get('name') not in PLAT or (w.get('country') or {}).get('code') not in (None, 'ES'): continue
        if s.get('type') not in TIPO or (s.get('weight') or 0) < 80 or not e.get('airstamp'): continue   # los poco conocidos son los que más fallan
        temp = e.get('season') or 1
        f = dt.datetime.fromisoformat(e['airstamp'].replace('Z', '+00:00')).astimezone(ES).date().isoformat()
        f = aj['fechas'].get(f"{s['name']}|{temp}", f)
        if not hoy.isoformat() <= f <= (hoy + dt.timedelta(days=DIAS)).isoformat(): continue
        t = aj['titulos'].get(s['name'], s['name'])
        if 1 < temp < 1900: t += f' · T{temp}'
        out[(s['id'], temp)] = {'t': t, 'p': PLAT[w['name']], 'f': f, 'g': TIPO[s['type']]}
    lista = sorted(out.values(), key=lambda x: (x['f'], x['t']))
    if len(lista) < MINIMO: sys.exit(f'Solo {len(lista)} estrenos: algo ha fallado, se deja la lista anterior')
    viejo = json.load(open(dst, encoding='utf-8')) if os.path.exists(dst) else {}
    if viejo.get('estrenos') == lista: print('Sin cambios'); return
    json.dump({'generado': ahora.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'fuente': 'TVmaze (https://www.tvmaze.com)',
               'licencia': 'CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)', 'estrenos': lista},
              open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(lista), 'estrenos')

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
