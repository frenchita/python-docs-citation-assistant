import argparse
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / os.environ.get('RAG_DB', '.indice.sqlite3')
STOP = set('a al cuál cuales cuáles cómo como con cuál de del donde dónde el en es la las lo los me o para por puedo que qué se sin son su un una y'.split())


def fragmentos():
    for path in sorted((ROOT / 'docs').glob('*.md')):
        text = path.read_text(encoding='utf-8')
        seen = set()
        for section in re.split(r'^## ', text, flags=re.MULTILINE)[1:]:
            anchor, _, body = section.partition('\n')
            anchor, body = anchor.strip(), body.strip()
            rel = path.relative_to(ROOT).as_posix()
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', anchor) or anchor in seen:
                raise ValueError(f'encabezado inválido o repetido en {rel}: {anchor}')
            if not body:
                raise ValueError(f'sección vacía en {rel}: {anchor}')
            seen.add(anchor)
            yield body, rel, anchor


def indexar():
    rows = list(fragmentos())
    if not rows:
        raise ValueError('no se encontraron secciones en docs/')
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('BEGIN')
        db.execute('''CREATE VIRTUAL TABLE IF NOT EXISTS fragmentos USING fts5(
            cuerpo, ruta UNINDEXED, ancla UNINDEXED,
            tokenize='unicode61 remove_diacritics 2'
        )''')
        db.execute('DELETE FROM fragmentos')
        db.executemany('INSERT INTO fragmentos VALUES (?, ?, ?)', rows)
    print(f'Fragmentos indexados: {len(rows)}')


def preguntar(pregunta):
    if not DB.is_file():
        raise ValueError('no existe el índice; ejecutá indexar primero')
    words = re.findall(r'[^\W_]+', pregunta.casefold())
    terms = list(dict.fromkeys(word for word in words if word not in STOP))
    row = None
    if terms:
        query = ' AND '.join(f'"{term}"' for term in terms)
        with closing(sqlite3.connect(DB.resolve().as_uri() + '?mode=ro', uri=True)) as db:
            row = db.execute('''SELECT cuerpo, ruta, ancla FROM fragmentos
                WHERE fragmentos MATCH ?
                ORDER BY bm25(fragmentos), ruta, ancla LIMIT 1''', (query,)).fetchone()
    if row is None:
        print('No encontré un fragmento que coincida con la pregunta.')
        return
    body, path, anchor = row
    print(f'{body}\n\n[Fuente: {anchor}]({path}#{anchor})')


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='accion', required=True)
    sub.add_parser('indexar')
    ask = sub.add_parser('preguntar')
    ask.add_argument('pregunta')
    args = parser.parse_args()
    try:
        if args.accion == 'indexar':
            indexar()
        else:
            preguntar(args.pregunta)
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
