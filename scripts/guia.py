#!/usr/bin/env python3
"""Convierte la guía de TV gratuita (XMLTV de EPG dobleM) en programas.json para ¿Qué veo TV?

Uso: python3 guia.py guiatv.xml programas.json [dias]
Solo guarda los canales de la app y los próximos días (3 por defecto).
"""
import sys, json, re, datetime as dt
import xml.etree.ElementTree as ET

# nombre en la app -> id del canal en la guía
CANALES = {
 'La 1':'La 1 HD','La 2':'La 2','Antena 3':'Antena 3 HD','Cuatro':'Cuatro HD','Telecinco':'Telecinco HD','laSexta':'La Sexta HD',
 'La Séptima':'La Séptima','FDF':'Factoría de Ficción','Nova':'Nova','Energy':'Energy','Atreseries':'Atreseries','Neox':'Neox',
 'Trece':'TRECE','Teledeporte':'Teledeporte','Be Mad':'Be Mad','DMAX':'DMAX','Canal 24 horas':'24 Horas','DKISS':'DKISS','Mega':'Mega',
 'Squirrel':'Squirrel TV','Squirrel Dos':'Squirrel 2','Divinity':'Divinity','Ten':'Ten','Boing':'Boing','Clan':'Clan','Real Madrid TV':'Real Madrid TV',
 'Canal Sur':'Canal Sur Andalucía','Andalucía TV':'Andalucía TV','TV3':'TV3','Esport3':'Esport3 Catalunya','SX3/33':'SX3',
 'ETB 1':'etb1','ETB 2':'etb2','TVG':'TVG','TVG 2':'TVG2','Telemadrid':'Telemadrid','La Otra':'La Otra','8Madrid':'8madrid TV',
 'TV Canaria':'TV Canaria','Atlántico TV':'Atlántico TV','Mírame TV':'Mírame TV','CMM':'CMM TV','TPA7':'TPA7 Asturias','TPA8':'TPA8 Asturias',
 'IB3':'IB3 TV Illes Balears','Canal Extremadura':'Canal Extremadura','La 7 RM':'La 7 Murcia','À Punt':'À Punt','La 7 CyLTV':'La 7 CyL',
 'La 7 Rioja':'La 7 Rioja','Navarra TV 1':'Navarra TV','Navarra TV 2':'Navarra TV 2','RTVCE':'Radio Televisión Ceuta','RTVM':'TV Melilla','Aragón TV':'Aragón TV',
 # canales de deporte de pago (Movistar Plus+ y DAZN): así salen los partidos con su canal y hora reales
 'M+ LaLiga':'M+ LaLiga HD','M+ LaLiga 2':'M+ LaLiga 2 HD','DAZN LaLiga':'DAZN LaLiga HD','DAZN LaLiga 2':'DAZN LaLiga 2 HD',
 'LaLiga TV Hypermotion':'LaLiga TV Hypermotion HD','LaLiga TV Hypermotion 2':'LaLiga TV Hypermotion 2',
 'M+ Liga de Campeones':'M+ Liga de Campeones HD','M+ Liga de Campeones 2':'M+ Liga de Campeones 2 HD','M+ Liga de Campeones 3':'M+ Liga de Campeones 3 HD',
 'M+ Deportes':'M+ Deportes HD','M+ Deportes 2':'M+ Deportes 2 HD','M+ Vamos':'M+ Vamos HD','DAZN 1':'DAZN 1 HD','DAZN 2':'DAZN 2 HD',
}
# los canales de deporte se guardan más días, para ver los partidos con antelación
DEPORTE = {'M+ LaLiga','M+ LaLiga 2','DAZN LaLiga','DAZN LaLiga 2','LaLiga TV Hypermotion','LaLiga TV Hypermotion 2','M+ Liga de Campeones',
 'M+ Liga de Campeones 2','M+ Liga de Campeones 3','M+ Deportes','M+ Deportes 2','M+ Vamos','DAZN 1','DAZN 2'}
DIAS_DEPORTE = 7
TIPOS = [('Películas',('cine','película','pelicula','film')),('Series',('serie',)),
         ('Noticias',('informaci','informativ','noticia','meteorolog','actualitat')),
         ('Deportes',('deporte','sport','fútbol','futbol','football','desport','baloncesto','tenis','motor - ','ciclismo')),
         ('Documentales',('documental',)),('Infantil',('infantil','dibujos','preescolar')),('Música',('música','musica','musical','concierto'))]
ESTILOS = {'drama':'Drama','comedia':'Comedia','thriller':'Thriller','acción':'Acción','accion':'Acción','policíaca':'Policiaca','policiaca':'Policiaca',
 'animación':'Animación','terror':'Terror','romántica':'Romántica','romance':'Romántica','ciencia ficción':'Ciencia ficción','aventura':'Aventura',
 'western':'Western','oeste':'Western','fantasía':'Fantasía','misterio':'Misterio','suspense':'Suspense','intriga':'Suspense','bélic':'Bélica','histori':'Histórica',
 'biogr':'Biográfica','musical':'Musical','humor':'Humor','naturaleza':'Naturaleza','cocina':'Cocina','motor':'Motor','familiar':'Familiar','crimen':'Crimen'}

def hora(s):
    return dt.datetime.strptime(s[:20], '%Y%m%d%H%M%S %z')

def clasifica(desc):
    cab = (desc or '').split('\n')[0].split('|')[0].lower()
    if cab.startswith('·') or cab.startswith('+') or re.fullmatch(r'\s*\d{4}\s*', cab): cab = ''
    tipo = next((t for t, claves in TIPOS if any(k in cab for k in claves)), 'Entretenimiento')
    estilo = next((v for k, v in ESTILOS.items() if k in cab), '')
    return tipo, estilo

def main(src, dst, dias=3):
    ids = {v: k for k, v in CANALES.items()}
    ahora = dt.datetime.now(dt.timezone.utc)
    fin = ahora + dt.timedelta(days=dias)
    out = []
    for _, el in ET.iterparse(src, events=('end',)):
        if el.tag != 'programme': continue
        c = ids.get(el.get('channel'))
        if c:
            s, e = hora(el.get('start')), hora(el.get('stop'))
            titulo = (el.findtext('title') or '').strip()
            tope = ahora + dt.timedelta(days=max(dias, DIAS_DEPORTE)) if c in DEPORTE else fin
            if e > ahora and s < tope and titulo and (e - s).total_seconds() >= 300:
                tipo, estilo = clasifica(el.findtext('desc'))
                out.append([titulo, c, int(s.timestamp() // 60), int((e - s).total_seconds() // 60), tipo, estilo])
        el.clear()
    out.sort(key=lambda x: (x[2], x[1]))
    datos = {'generado': ahora.strftime('%Y-%m-%dT%H:%MZ'), 'fuente': 'EPG dobleM (guía comunitaria gratuita)',
             'campos': ['titulo', 'canal', 'inicio_min_epoch', 'duracion_min', 'tipo', 'estilo'], 'programas': out}
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, separators=(',', ':'))
    canales = sorted({p[1] for p in out})
    print(f'{len(out)} programas de {len(canales)} canales; faltan: {sorted(set(CANALES) - set(canales))}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
