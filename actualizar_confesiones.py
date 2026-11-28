#!/usr/bin/env python3
"""
Lee los archivos de la carpeta "confesiones" (confesiones de fe, catecismos y credos), los normaliza a un formato limpio
y genera lo que necesita index.html:

  confesiones/catalogo.json        lista de confesiones disponibles
  confesiones/datos/<id>.json      cada confesión normalizada (capítulos, párrafos y textos de prueba)

Después sube a GitHub: confesiones/catalogo.json y la carpeta confesiones/datos/ (y el PDF, si usas GitHub Actions).

Uso:
  python3 actualizar_confesiones.py                  # procesa una vez
  python3 actualizar_confesiones.py --cada 60        # vuelve a revisar cada 60 segundos
  python3 actualizar_confesiones.py --carpeta RUTA   # otra carpeta (por defecto "confesiones" junto al script)

Tipos de documento (todos van en la misma carpeta "confesiones"): confesiones de fe, catecismos y credos.
El tipo se toma del campo "tipo" del JSON ("confesion", "catecismo" o "credo") o, si no existe, del nombre del
archivo: si contiene "catecismo" -> catecismo, si contiene "credo" -> credo, si no -> confesión.

Formatos de entrada admitidos:
  1. PDF (recomendado para confesiones): da el mejor resultado. Necesita:  pip install pdfplumber
     Está ajustado a la "Edición de Lectura" (una columna, notas al pie en cuerpo menor, capítulos con
     número grande), como confesion-bautista-1689.pdf. Si hay un PDF y un JSON con el mismo nombre, se usa el PDF.
  2. Catecismos, lista de preguntas y respuestas (se agrupan de 10 en 10 o por "seccion"):
       [{"numero": 1, "pregunta": "...", "respuesta": "...", "refs": "Rom. 11:36; 1 Cor. 10:31"}, ...]
     También valen las claves question/answer/q/a, o {"titulo": "...", "preguntas": [ ... ]}.
  3. Credos: un .json con texto ({"titulo": "Credo Apostólico", "texto": "..."}) o una lista de cadenas
     (cada cadena es un párrafo). Se muestran como una sola sección.
  4. Formato limpio (para cualquier tipo): {"tipo": "confesion", "titulo": "...", "secciones": [{"titulo": "...",
     "parrafos": [{"n": "1.1", "q": "(pregunta opcional)", "t": "texto", "notas": [{"n": 1, "t": "Isa. 8:20"}]}]}]}
     (en "t" se puede usar <i>cursiva</i> y [[1]] para marcar dónde va la nota 1).
  5. Texto extraído de un PDF y guardado como JSON fragmentado (claves = trozos de texto con valor null).
     Se reconstruye lo que se puede, pero suele quedar desordenado: es preferible usar el PDF.
Solo el PDF requiere una biblioteca extra (pdfplumber); el resto usa únicamente la biblioteca estándar de Python 3.8+.
"""
import argparse, json, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path

IGNORAR = {'catalogo.json'}
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def slug(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'confesion'


def texto_de(d):
    if isinstance(d, str):
        return d
    if isinstance(d, list) and d and all(isinstance(x, str) for x in d):
        return '\n'.join(d)
    if isinstance(d, dict) and d and all(v is None for v in d.values()):
        return ';'.join(d.keys())          # el texto original fue cortado en cada ";"
    return None


# ---------------------------------------------------------------- análisis de texto extraído
RE_PARR = re.compile(r'^(\d{1,2})\.([\dlIO]{1,2})\s+(\S.*)$')   # tolera "2.l" (OCR) en vez de "2.1"
RE_NOTA = re.compile(r'^\s*(\d{1,3})\s+(?:(?:[123]\s?)?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{1,8}\.?\s*\d|Notas? de(?:l| los)? traductor)')
RE_PAG = re.compile(r'^\s*(?:\d{1,3}|[ivxlc]{1,6})\s*$')


def clave(ln):
    s = re.sub(r'\s+', ' ', ln.replace('\t', ' ')).strip()
    s = re.sub(r'^(?:\d+|[ivxlc]+) ', '', s)
    s = re.sub(r' (?:\d+|[ivxlc]+)$', '', s)
    return s.strip()


def cabeceras(lineas):
    c = Counter(clave(l) for l in lineas if 3 < len(l.strip()) < 90 and clave(l) != l.strip())
    return {k for k, n in c.items() if n >= 4 and k}


def indice(t):
    i = t.find('Índice de contenido')
    seg = t[i:i + 6000] if i >= 0 else t[:6000]
    caps = {}
    for m in re.finditer(r'(?<![\d.])(\d{1,2})\.\s+([^.]+?)\s*\.{3,}', seg):
        n = int(m.group(1))
        if n not in caps:
            caps[n] = re.sub(r'\s+', ' ', m.group(2)).strip()
    return caps


def _n(x):
    return re.sub(r'\s+', ' ', x).strip().lower()


def limpiar(lineas, cab, titulos):
    tl = [(_n(t), t, n) for t, n in titulos]
    sufijos = []
    for _, t, n in tl:
        w = t.split()
        for i in range(len(w) - 1):
            sufijos.append((' '.join(w[i:]), n))
    sufijos.sort(key=lambda x: -len(x[0]))
    pat = [re.compile(r'\s*\b' + re.escape(suf) + r'\s+' + str(n) + r'\s*$') for suf, n in sufijos]

    def es_frag(ln):
        k = _n(ln)
        return len(k.split()) >= 2 and any(k in t for t, _, _ in tl)

    out = []
    for ln in lineas:
        if not ln.strip():
            continue
        if RE_PAG.match(ln) or (clave(ln) in cab and clave(ln) != ln.strip()):
            continue
        if ln.startswith('\t') and len(ln.strip()) < 45 and not RE_NOTA.match(ln):
            continue
        if '\t' in ln and not RE_NOTA.match(ln) and ln.rsplit('\t', 1)[-1].strip()[-1:].isdigit():
            ln = re.sub(r'\s*\t+\s*[^\t\n]{0,45}?\s*\d{1,3}\s*$', '', ln)
        for p in pat:
            ln = p.sub('', ln)
        if es_frag(ln) and not RE_PARR.match(ln.strip()):
            if out and re.search(r'\s\d{1,2}\s*$', out[-1]) and not RE_NOTA.match(out[-1]):
                out[-1] = re.sub(r'\s\d{1,2}\s*$', '', out[-1])     # número de capítulo pegado antes del título partido
            continue
        if ln.strip():
            out.append(ln)
    return out


def pulir(s):
    s = s.replace('¾', '—').replace('\ufeff', '')
    s = re.sub(r'(?<=[a-záéíóúñ])-\s?(?=[a-záéíóúñ])', '', s)   # guiones de fin de línea del PDF
    return re.sub(r'\s+', ' ', s).strip()


def entradas_nota(ln):
    res = {}
    for trozo in re.split(r'\s\|\s', ln.strip()):
        m = re.match(r'^(\d{1,3})\s+(.*)$', trozo.strip())
        if m:
            res[int(m.group(1))] = pulir(m.group(2))
    return res


def marcar(parrafos, notas):
    """Inserta [[k]] donde el texto trae pegado el número de la nota k (sin exigir orden: el PDF mezcla columnas)."""
    usados_total = set()
    tok = re.compile(r'(?<=[A-Za-zÁ-ÿ\.\,;:\)\]»”"\'—])(\d{1,2})(?=[\s\.\,;:\)»”\-—]|$)|(?<=[\.\,;:\)])(\d{1,2})(?=[A-Za-zÁ-ÿ¿¡])')
    for p in parrafos:
        usados = []

        def sub(m):
            k = int(m.group(1) or m.group(2))
            if k in notas and k not in usados_total:
                usados_total.add(k)
                usados.append(k)
                return '[[%d]]' % k
            return m.group(0)
        p['t'] = tok.sub(sub, p['t'])
        if usados:
            p['notas'] = [{'n': j, 't': notas[j]} for j in sorted(usados)]
    return sorted(set(notas) - usados_total)


def bloques_por_puntuacion(lineas):
    """Une líneas cortadas por saltos de página hasta que una termine en puntuación final."""
    res, buf = [], ''
    for ln in lineas:
        buf = (buf + ' ' + ln.strip()).strip()
        if re.search(r'[.!?:»”)]\s*$', buf):
            res.append(buf)
            buf = ''
    if buf:
        res.append(buf)
    return res


def analizar(texto, nombre):
    texto = texto.replace('\r', '')
    caps = indice(texto)
    titulos = [(t, n) for n, t in caps.items()]
    m1 = re.search(r'(?m)^1\.1\s', texto)
    if not m1:
        raise ValueError('no se encontraron párrafos numerados (1.1, 1.2 …)')
    ini_cap = m1.start()
    me = re.search(r'LECTOR\s+Juicioso e Imparcial', texto)
    ini_ep = me.end() if me and me.end() < ini_cap else None
    ma = next((m for m in re.finditer(r'(?m)^[ \t]*Apéndice[ \t]*$', texto) if m.start() > ini_cap), None)
    fin_cap = ma.start() if ma else len(texto)
    lineas_todas = texto.split('\n')
    cab = cabeceras(lineas_todas)
    secciones, avisos = [], []

    # --- epístola
    if ini_ep is not None:
        lin = limpiar(texto[ini_ep:ini_cap].split('\n'), cab, titulos)
        notas, cuerpo = {}, []
        for ln in lin:
            (notas.update(entradas_nota(ln)) if RE_NOTA.match(ln) else cuerpo.append(ln))
        pars = [{'n': '', 't': pulir(b)} for b in bloques_por_puntuacion(cuerpo)]
        marcar(pars, notas)
        secciones.append({'id': 'prologo', 'tipo': 'intro', 'titulo': 'Para el lector juicioso e imparcial', 'parrafos': pars})

    # --- capítulos
    lin = limpiar(texto[ini_cap:fin_cap].split('\n'), cab, titulos)
    por_cap, notas_cap, cur, capn = {}, {}, None, 0
    for ln in lin:
        m = RE_PARR.match(ln.strip())
        if m and 1 <= int(m.group(1)) <= max(40, len(caps)) and int(m.group(1)) in (capn, capn + 1):
            capn = int(m.group(1))
            pn = m.group(2).replace('l', '1').replace('I', '1').replace('O', '0')
            cur = {'n': f'{m.group(1)}.{pn}', 't': m.group(3)}
            por_cap.setdefault(capn, []).append(cur)
            continue
        if RE_NOTA.match(ln):
            notas_cap.setdefault(capn, {}).update(entradas_nota(ln))
            continue
        if cur:
            cur['t'] += ' ' + ln.strip()
    for n in sorted(por_cap):
        pars = por_cap[n]
        for p in pars:
            p['t'] = pulir(p['t'])
        sobran = marcar(pars, notas_cap.get(n, {}))
        extra = [{'n': j, 't': notas_cap[n][j]} for j in sobran]
        nums = [int(p['n'].split('.')[1]) for p in pars]
        if nums != list(range(1, len(nums) + 1)):
            avisos.append(f'capítulo {n}: numeración de párrafos {nums}')
        if sobran:
            avisos.append(f'capítulo {n}: textos de prueba sin marca en el texto {sobran}')
        sec = {'id': f'cap{n}', 'tipo': 'capitulo', 'numero': n, 'titulo': caps.get(n, f'Capítulo {n}'), 'parrafos': pars}
        if extra:
            sec['notas_extra'] = extra
        secciones.append(sec)
    faltan = [n for n in caps if n not in por_cap]
    if faltan:
        avisos.append(f'capítulos del índice sin texto: {faltan}')

    # --- apéndice
    if ma:
        resto = texto[ma.end():]
        fin = resto.find('FINIS')
        cuerpo_t, cola = (resto[:fin], resto[fin + 5:]) if fin >= 0 else (resto, '')
        lin = limpiar(cuerpo_t.split('\n'), cab, titulos)
        notas = {}
        for ln in limpiar(cola.split('\n'), cab, titulos):
            if RE_NOTA.match(ln):
                notas.update(entradas_nota(ln))
        cuerpo = []
        for ln in lin:
            (notas.update(entradas_nota(ln)) if RE_NOTA.match(ln) else cuerpo.append(ln))
        pars = [{'n': '', 't': pulir(b)} for b in bloques_por_puntuacion(cuerpo)]
        marcar(pars, notas)
        secciones.append({'id': 'apendice', 'tipo': 'apendice', 'titulo': 'Apéndice', 'parrafos': pars})

    cab_conf = [k for k in cab if 'Confesión' in k]
    titulo = max(cab_conf, key=len) if cab_conf else nombre.replace('-', ' ').replace('_', ' ').title()
    año = re.search(r'(1[5-9]\d\d)', nombre)
    if año and año.group(1) not in titulo:
        titulo += f' ({año.group(1)})'
    lic = re.search(r'Se otorga permiso expreso[^\n]*', texto)
    return {'id': slug(nombre), 'titulo': titulo, 'idioma': 'es', 'licencia': pulir(lic.group(0)) if lic else '',
            'secciones': secciones}, avisos


# ---------------------------------------------------------------- análisis de PDF (edición de lectura, una columna)
def _fam(c):
    return c['fontname'].split('+')[-1]


def _lineas(chars, marcas, fmt):
    """Agrupa caracteres en líneas por su línea base y devuelve [{'x0','top','items'}], con las marcas (superíndices) ya ubicadas."""
    lins = []
    for c in sorted(chars, key=lambda c: (c['bottom'], c['x0'])):
        if lins and abs(c['bottom'] - lins[-1]['ref']) <= 3:
            lins[-1]['cs'].append(c)
        else:
            lins.append({'ref': c['bottom'], 'cs': [c], 'ms': []})
    for m in marcas:
        mid = (m['top'] + m['bottom']) / 2
        mejor = min(lins, key=lambda l: 0 if min(x['top'] for x in l['cs']) - 3 <= mid <= max(x['bottom'] for x in l['cs']) + 3
                    else min(abs(mid - min(x['top'] for x in l['cs'])), abs(mid - max(x['bottom'] for x in l['cs'])))) if lins else None
        if mejor:
            mejor['ms'].append(m)
    res = []
    for l in lins:
        items = sorted([(c, False) for c in l['cs']] + [(m, True) for m in l['ms']], key=lambda t: t[0]['x0'])
        res.append({'x0': min(c['x0'] for c in l['cs']), 'top': min(c['top'] for c in l['cs']), 'items': items, 'fmt': fmt})
    return sorted(res, key=lambda l: l['top'])


def _texto(items, fmt):
    out, ital, num = [], False, ''
    for c, es_marca in items:
        if es_marca:
            num += c['text']
            continue
        if num:
            out.append(fmt % num)
            num = ''
        t = c['text'].replace('\u00a0', ' ').replace('¾', '—')
        if not t.strip() and t != ' ':
            continue
        it = ital if t == ' ' else 'Italic' in _fam(c)
        if it and not ital:
            out.append('<i>')
        if not it and ital:
            out.append('</i>')
        ital = it
        out.append(t)
    if num:
        out.append(fmt % num)
    if ital:
        out.append('</i>')
    s = ''.join(out)
    s = re.sub(r'</i>(\s*)<i>', r'\1', s)
    return re.sub(r'(\s+)</i>', r'</i>\1', s)


def _unir(a, b):
    if re.search(r'[A-Za-záéíóúñ]-$', a) and b[:1].islower():
        return a[:-1] + b
    if re.search(r'\d-$', a) and b[:1].isdigit():
        return a + b
    return (a + ' ' + b) if a else b


def _fin(s):
    return re.sub(r'\s+', ' ', s).strip()


def leer_pagina(pg):
    chs = [c for c in pg.chars if (c['top'] >= 50 or c['size'] >= 15) and c['text'] not in ('\t', '\x00')]
    drop = [c for c in chs if 60 <= c['size'] < 100 and _fam(c) == 'Baskerville']
    tit = [c for c in chs if c['size'] >= 15 and c not in drop]
    rest = [c for c in chs if c not in drop and c not in tit]
    es_fn_txt = lambda c: round(c['size'], 1) in (11.0, 10.1)          # texto de las notas al pie
    es_fn_num = lambda c: c['text'].strip().isdigit() and round(c['size'], 1) in (7.0, 6.5) and _fam(c) == 'Baskerville'
    esm = lambda c: c['text'].strip().isdigit() and c['size'] < 9 and not es_fn_num(c)   # marca de nota en el cuerpo
    notas = [c for c in rest if es_fn_txt(c) or es_fn_num(c)]
    cuerpo = [c for c in rest if c not in notas]
    L = _lineas([c for c in cuerpo if not esm(c)], [c for c in cuerpo if esm(c)], '[[%s]]')
    for l in L:
        l['text'], l['pn'], l['drop'] = None, '', False
        its, cs = l['items'], [c for c, m in l['items'] if not m]
        k = 0
        while k < len(cs) and cs[k]['fontname'].endswith('Bold'):
            k += 1
        if k:
            l['pn'] = re.sub(r'^(\d+)\.[lI1]$', r'\g<1>.1', ''.join(c['text'] for c in cs[:k]).strip())
            l['items'] = [t for t in its if not (not t[1] and t[0] in cs[:k])]
    if drop and L:
        d = drop[0]
        cand = [l for l in L if l['top'] >= d['top'] - 8]
        if cand:
            cand[0]['items'] = [(d, False)] + cand[0]['items']
            cand[0]['drop'] = True
    izq = Counter(round(l['x0']) for l in L).most_common(1)[0][0] if L else 0      # el margen izquierdo alterna entre páginas pares e impares
    for l in L:
        l['izq'] = izq
        l['text'] = _fin(_texto(l['items'], '[[%s]]'))
    # notas al pie
    ntx = [c for c in notas if not es_fn_num(c)]
    nmk = [c for c in notas if es_fn_num(c)]
    NL = _lineas(ntx, nmk, '⟦%s⟧')
    acum = ''
    for l in NL:
        acum = _unir(acum, _fin(_texto(l['items'], '⟦%s⟧')))
    partes = re.split(r'⟦(\d+)⟧', acum)
    cont = _fin(partes[0])
    lista = [(int(partes[i]), re.sub(r'\s*\|\s*$', '', _fin(partes[i + 1]))) for i in range(1, len(partes) - 1, 2)]
    info = {'num': None, 'titulo': ''}
    if tit:
        nums = [c['text'] for c in tit if c['size'] >= 100 and c['text'].strip().isdigit() or (c['size'] >= 100 and c['text'].strip())]
        m = re.search(r'\d+', ''.join(nums))
        info['num'] = m.group(0) if m else None      # texto; se resuelve en analizar_pdf (el PDF repite el número en algún capítulo)
        info['titulo'] = _fin(''.join(c['text'] for c in sorted([c for c in tit if c['size'] < 100], key=lambda c: (round(c['top'] / 6), c['x0']))))
        info['top'] = max(c['bottom'] for c in tit)
    return L, lista, cont, info


def analizar_pdf(ruta, nombre):
    try:
        import pdfplumber
    except ImportError:
        raise ValueError('para leer PDFs instala pdfplumber:  pip install pdfplumber')
    secs, avisos = [], []
    with pdfplumber.open(str(ruta)) as pdf:
        paginas = [leer_pagina(pg) for pg in pdf.pages[:200]]
        ini = next((i for i, p in enumerate(paginas) if 'LECTOR' in p[3]['titulo'].upper() or (p[3]['num'] == 1)), None)
        if ini is None:
            raise ValueError('no se encontró el inicio (Para el lector / capítulo 1)')
        sec, ult = None, 0
        for i in range(ini, len(paginas)):
            L, notas, cont, info = paginas[i]
            t = info['titulo']
            if 'FINIS' in t.upper():
                if sec:
                    sec['lineas'] += [l for l in L if l['top'] < info['top'] - 20]
                    if cont and sec['notas']:
                        sec['notas'][max(sec['notas'])] += ' ' + cont
                    for n, tx in notas:
                        sec['notas'][n] = tx
                break
            if t or info['num']:
                num = None
                if info['num']:
                    d = info['num']
                    h = len(d) // 2
                    cands = [d] + ([d[:h]] if len(d) % 2 == 0 and d[:h] == d[h:] else [])
                    num = next((int(c) for c in cands if int(c) == ult + 1), int(d))
                    ult = num
                info['num'] = num
                tl = re.sub(r'\b[A-ZÁÉÍÓÚÑ]{3,}\b', lambda m: m.group(0).lower(), t)
                tl = t.lower().capitalize() if 'LECTOR' in t.upper() else tl[:1].upper() + tl[1:]
                tipo = 'capitulo' if info['num'] else ('apendice' if tl.lower().startswith('apéndice') else 'intro')
                sec = {'tipo': tipo, 'num': info['num'], 'titulo': tl.strip(), 'lineas': [], 'notas': {}}
                secs.append(sec)
            sec['lineas'] += L
            if cont and sec['notas']:
                sec['notas'][max(sec['notas'])] = _unir(sec['notas'][max(sec['notas'])], cont)
            for n, tx in notas:
                sec['notas'][n] = tx
        cab = ''
        if ini + 1 < len(pdf.pages):
            cab = _fin(''.join(c['text'] for c in pdf.pages[ini + 1].chars if c['top'] < 50 and 'Italic' in _fam(c)))
        licencia = ''
        for pg in pdf.pages[:8]:
            m = re.search(r'Se otorga permiso expreso.*?texto\.', _fin(pg.extract_text() or ''))
            if m:
                licencia = m.group(0)
                break
    salida = []
    for s in secs:
        ls = s['lineas']
        pars, cur, ant = [], None, ''
        for l in ls:
            prev = cur is not None and re.search(r'[.:!?»”)]\s*(</i>)?$', ant)
            nuevo = bool(l['pn']) or l['drop'] or (s['tipo'] != 'capitulo' and l['x0'] - l['izq'] > 4 and prev)
            if cur is None or nuevo:
                cur = {'n': l['pn'], 't': l['text']}
                pars.append(cur)
            else:
                cur['t'] = _unir(cur['t'], l['text'])
            ant = l['text']
        usados = set()
        for p in pars:
            p['t'] = re.sub(r'\s+(\[\[\d+\]\])', r'\1', _fin(p['t']))
            ns = [int(n) for n in re.findall(r'\[\[(\d+)\]\]', p['t'])]
            nl = [{'n': n, 't': s['notas'][n]} for n in ns if n in s['notas'] and n not in usados]
            usados.update(x['n'] for x in nl)
            if nl:
                p['notas'] = nl
            falt = [n for n in ns if n not in s['notas']]
            if falt:
                avisos.append(f'{s["titulo"]}: marcas sin nota {falt}')
        extra = [{'n': n, 't': t} for n, t in sorted(s['notas'].items()) if n not in usados]
        if extra:
            avisos.append(f'{s["titulo"]}: notas sin marca {[e["n"] for e in extra]}')
        sid = {'capitulo': f'cap{s["num"]}', 'apendice': 'apendice', 'intro': 'prologo'}[s['tipo']]
        sec = {'id': sid, 'tipo': s['tipo'], 'titulo': s['titulo'], 'parrafos': pars}
        if s['num']:
            sec['numero'] = s['num']
        if extra:
            sec['notas_extra'] = extra
        salida.append(sec)
        if s['tipo'] == 'capitulo':
            nums = [int(p['n'].split('.')[1]) for p in pars if re.match(r'^\d+\.\d+$', p['n'])]
            if nums != list(range(1, len(nums) + 1)) or any(not p['n'] for p in pars):
                avisos.append(f'capítulo {s["num"]}: numeración de párrafos {[p["n"] for p in pars]}')
    titulo = cab or nombre.replace('-', ' ').title()
    año = re.search(r'(1[5-9]\d\d)', nombre)
    if año and año.group(1) not in titulo:
        titulo += f' ({año.group(1)})'
    return {'id': slug(nombre), 'titulo': titulo, 'idioma': 'es', 'licencia': licencia, 'secciones': salida}, avisos


# ---------------------------------------------------------------- catecismos y credos
TIPOS = ('confesion', 'catecismo', 'credo')


def tipo_de(nombre, d=None):
    if isinstance(d, dict) and d.get('tipo') in TIPOS:
        return d['tipo']
    n = slug(nombre)
    if re.search(r'catecism|catechism', n):
        return 'catecismo'
    if re.search(r'credo|creed|simbolo', n):
        return 'credo'
    return 'confesion'


def _g(x, ks):
    return next((x[k] for k in ks if x.get(k) not in (None, '')), None)


def _preguntas(d):
    lst = d
    if isinstance(d, dict):
        lst = next((d[k] for k in ('preguntas', 'questions', 'qa', 'items', 'catecismo', 'catechism', 'data') if isinstance(d.get(k), list)), None)
    if not (isinstance(lst, list) and lst and all(isinstance(x, dict) for x in lst)):
        return None
    if not all(_g(x, ('pregunta', 'question', 'q')) and _g(x, ('respuesta', 'answer', 'a')) for x in lst[:5]):
        return None
    return lst


def _qa_a_doc(lst, d, nombre):
    clave_sec = next((k for k in ('seccion', 'section', 'grupo', 'group', 'dia', 'lord_day') if any(x.get(k) not in (None, '') for x in lst)), None)
    pars = []
    for i, x in enumerate(lst):
        n = _g(x, ('numero', 'number', 'n', 'id')) or i + 1
        p = {'n': str(n), 'q': _fin(str(_g(x, ('pregunta', 'question', 'q')))), 't': _fin(str(_g(x, ('respuesta', 'answer', 'a'))))}
        refs = _g(x, ('refs', 'referencias', 'textos', 'pruebas', 'proofs', 'scripture', 'scriptures'))
        if refs:
            refs = '; '.join(map(str, refs)) if isinstance(refs, list) else str(refs)
            p['t'] += '[[1]]'
            p['notas'] = [{'n': 1, 't': _fin(refs)}]
        pars.append((str(x.get(clave_sec, '')) if clave_sec else '', p))
    grupos = []
    if clave_sec:
        for k, p in pars:
            if not grupos or grupos[-1][0] != k:
                grupos.append((k, []))
            grupos[-1][1].append(p)
        grupos = [((f'Sección {k}' if k.isdigit() else k) or 'Preguntas', ps) for k, ps in grupos]
    else:
        ps = [p for _, p in pars]
        for i in range(0, len(ps), 10):
            ch = ps[i:i + 10]
            grupos.append((f'Preguntas {ch[0]["n"]}–{ch[-1]["n"]}', ch))
    titulo = (d.get('titulo') or d.get('title') or d.get('nombre') or d.get('name')) if isinstance(d, dict) else None
    secs = [{'id': f's{i + 1}', 'tipo': 'preguntas', 'titulo': tt, 'parrafos': ps} for i, (tt, ps) in enumerate(grupos)]
    return {'id': slug(nombre), 'titulo': titulo or nombre.replace('-', ' ').replace('_', ' ').title(), 'idioma': (d.get('idioma', 'es') if isinstance(d, dict) else 'es'),
            'licencia': (d.get('licencia', '') if isinstance(d, dict) else ''), 'secciones': secs}


def _credo(texto, nombre, d):
    texto = texto.replace('\r', '')
    partes = [_fin(p) for p in re.split(r'\n\s*\n', texto) if p.strip()]
    if len(partes) < 2:
        partes = [_fin(l) for l in texto.split('\n') if l.strip()]
    titulo = (d.get('titulo') or d.get('title') or d.get('nombre')) if isinstance(d, dict) else None
    titulo = titulo or nombre.replace('-', ' ').replace('_', ' ').title()
    return {'id': slug(nombre), 'titulo': titulo, 'idioma': (d.get('idioma', 'es') if isinstance(d, dict) else 'es'),
            'licencia': (d.get('licencia', '') if isinstance(d, dict) else ''),
            'secciones': [{'id': 'texto', 'tipo': 'credo', 'titulo': titulo, 'parrafos': [{'n': '', 't': p} for p in partes]}]}


# ---------------------------------------------------------------- generación
def normalizar(d, nombre):
    tipo = tipo_de(nombre, d)
    if isinstance(d, dict) and isinstance(d.get('secciones'), list):
        doc = {'id': slug(d.get('id') or nombre), 'tipo': tipo, 'titulo': d.get('titulo') or nombre, 'idioma': d.get('idioma', 'es'),
               'licencia': d.get('licencia', ''), 'secciones': d['secciones']}
        return doc, []
    qa = _preguntas(d)
    if qa:
        doc = _qa_a_doc(qa, d, nombre)
        doc['tipo'] = 'catecismo' if tipo == 'confesion' else tipo
        return doc, []
    src = d
    if isinstance(d, dict):
        src = next((d[k] for k in ('texto', 'text', 'credo', 'creed') if isinstance(d.get(k), (str, list))), d)
    t = texto_de(src)
    if t is None:
        raise ValueError('formato no reconocido')
    try:
        doc, av = analizar(t, nombre)
    except ValueError:
        if tipo != 'credo' and len(t) > 12000:
            raise
        doc, av = _credo(t, nombre, d), []
        tipo = 'credo' if tipo == 'confesion' else tipo
    doc['tipo'] = tipo
    return doc, av


def leer(ruta):
    if ruta.suffix.lower() == '.pdf':
        doc, av = analizar_pdf(ruta, ruta.stem)
        doc['tipo'] = tipo_de(ruta.stem)
        return doc, av
    return normalizar(json.loads(ruta.read_text(encoding='utf-8-sig')), ruta.stem)


def archivos(carpeta):
    todos = list(carpeta.rglob('*.json')) + list(carpeta.rglob('*.pdf'))
    for p in sorted(todos, key=lambda p: str(p).lower()):
        rel = p.relative_to(carpeta)
        if rel.parts[0] == 'datos' or p.name.lower() in IGNORAR or any(x.startswith('.') for x in rel.parts):
            continue
        yield p, rel


def escribir(ruta, texto):
    if not ruta.exists() or ruta.read_text(encoding='utf-8') != texto:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding='utf-8')
        return True
    return False


def actualizar(carpeta):
    print(f'[{time.strftime("%H:%M:%S")}] Buscando confesiones en {carpeta} ...')
    grupos = {}
    for ruta, rel in archivos(carpeta):
        grupos.setdefault(str(rel.with_suffix('')), []).append((ruta, rel))
    if not grupos:
        print('  No hay archivos .pdf ni .json en esta carpeta. Pon aquí las confesiones (por ejemplo confesion-bautista-1689.pdf).')
    catalogo, ids, cambios = [], set(), 0
    for lista in grupos.values():
        lista.sort(key=lambda t: t[0].suffix.lower() != '.pdf')          # el PDF tiene prioridad sobre el JSON
        doc = None
        for ruta, rel in lista:
            try:
                doc, avisos = leer(ruta)
                break
            except Exception as e:
                print(f'  - {rel}: no se pudo leer ({e})')
        if doc is None:
            continue
        if len(lista) > 1 and rel.suffix.lower() == '.pdf':
            print(f'  · {rel.with_suffix("")}: se usa el PDF y se ignora el JSON del mismo nombre')
        if doc['id'] in ids:
            doc['id'] = slug(str(rel)[:-4])
        ids.add(doc['id'])
        pars = sum(len(s['parrafos']) for s in doc['secciones'])
        notas = sum(len(p.get('notas', [])) for s in doc['secciones'] for p in s['parrafos'])
        txt = json.dumps(doc, ensure_ascii=False, separators=(',', ':'))
        cambios += escribir(carpeta / 'datos' / f'{doc["id"]}.json', txt)
        catalogo.append({'id': doc['id'], 'tipo': doc.get('tipo', 'confesion'), 'titulo': doc['titulo'], 'idioma': doc['idioma'], 'file': f'datos/{doc["id"]}.json',
                         'origen': rel.as_posix(), 'secciones': len(doc['secciones']), 'parrafos': pars,
                         'size': len(txt.encode('utf-8')), 'licencia': doc['licencia']})
        print(f'  + {rel} [{doc.get("tipo", "confesion")}]: "{doc["titulo"]}" — {len(doc["secciones"])} secciones, {pars} párrafos, {notas} textos de prueba')
        for a in avisos:
            print(f'      aviso: {a}')
    if grupos and not catalogo:
        print('  Ningún archivo se pudo procesar: revisa los mensajes anteriores (los PDF requieren:  pip install pdfplumber).')
    cambios += escribir(carpeta / 'catalogo.json', json.dumps(catalogo, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(catalogo)} confesión(es) en el catálogo.')
    print('Archivos actualizados.' if cambios else 'Sin cambios.')


def firma(carpeta):
    return tuple((str(r), p.stat().st_size, p.stat().st_mtime_ns) for p, r in archivos(carpeta))


def main():
    base = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description='Normaliza las confesiones de fe .json y genera catalogo.json.')
    ap.add_argument('--carpeta', type=Path, default=base / 'confesiones')
    ap.add_argument('--cada', type=int, default=0, metavar='SEG')
    a = ap.parse_args()
    carpeta = a.carpeta.resolve()
    if not carpeta.is_dir():
        sys.exit(f'No existe la carpeta {carpeta}. Créala y pon dentro los .json de las confesiones.')
    actualizar(carpeta)
    if a.cada > 0:
        print(f'Vigilando la carpeta cada {a.cada} s. Ctrl+C para salir.')
        ultima = firma(carpeta)
        try:
            while True:
                time.sleep(a.cada)
                f = firma(carpeta)
                if f != ultima:
                    ultima = f
                    actualizar(carpeta)
        except KeyboardInterrupt:
            print('\nDetenido.')


if __name__ == '__main__':
    main()
