#!/usr/bin/env python3
"""Genera el par para flashear: el mismo codigo sin comentarios, sin
docstrings y sin lineas en blanco.

    python3 generar.py mbSnake

El editor de python.microbit.org guarda el fuente TAL CUAL en el sistema de
archivos del micro:bit, y hay unos 30 KB para main.py mas microbitml.py
juntos. Los comentarios -que son la mitad del valor del repo para quien lee-
no le sirven de nada al dispositivo y no entran: con ellos el editor falla
con "failed to build the HEX file - there is no space left", un mensaje que
no dice nada de tamanos.

Los archivos con comentarios siguen siendo los maestros: se editan esos. Esta
herramienta produce los de <actividad>/flash/, que son los que se suben al
editor web con esos mismos nombres.

Encuentra la raiz del repo buscando microbitml.py hacia arriba, asi que
funciona con la skill instalada en el repo o en ~/.claude/skills/.
"""
import ast
import io
import os
import sys
import tokenize

# Umbral conservador para avisar. El limite real del editor no esta
# documentado y depende de como se reparten los bytes entre los dos archivos,
# porque el sistema de archivos del micro:bit guarda cada uno en bloques
# redondeados hacia arriba. El indicador de espacio del editor es la unica
# cifra autoritativa; esto es solo una alarma temprana.
PRESUPUESTO = 20000


def raiz_del_repo(desde=None):
    camino = os.path.abspath(desde or os.getcwd())
    while True:
        if os.path.exists(os.path.join(camino, 'microbitml.py')):
            return camino
        padre = os.path.dirname(camino)
        if padre == camino:
            raise SystemExit('no encuentro microbitml.py hacia arriba: '
                             'corre esto desde adentro del repo')
        camino = padre


def lineas_de_docstring(src):
    """Numeros de linea (1-based) que ocupan los docstrings."""
    fuera = set()
    arbol = ast.parse(src)
    conductos = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    for nodo in [arbol] + [n for n in ast.walk(arbol)
                           if isinstance(n, conductos)]:
        cuerpo = getattr(nodo, 'body', None)
        if not cuerpo:
            continue
        primero = cuerpo[0]
        if (isinstance(primero, ast.Expr)
                and isinstance(primero.value, ast.Constant)
                and isinstance(primero.value.value, str)):
            if len(cuerpo) == 1:
                continue        # era la unica sentencia: sacarla rompe
            for n in range(primero.lineno, primero.end_lineno + 1):
                fuera.add(n)
    return fuera


def rangos_de_comentario(src):
    """{linea: [(col_ini, col_fin), ...]} de los tokens COMMENT.

    Se usa tokenize y no una busqueda de '#' para no romper un '#' que este
    adentro de un string.
    """
    porlinea = {}
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            porlinea.setdefault(tok.start[0], []).append((tok.start[1],
                                                          tok.end[1]))
    return porlinea


def minificar(src):
    sin_doc = lineas_de_docstring(src)
    comentarios = rangos_de_comentario(src)
    salida = []
    for i, linea in enumerate(src.split('\n'), start=1):
        if i in sin_doc:
            continue
        for ini, fin in sorted(comentarios.get(i, []), reverse=True):
            linea = linea[:ini] + linea[fin:]
        linea = linea.rstrip()
        if not linea:
            continue
        salida.append(linea)
    return '\n'.join(salida) + '\n'


def main(argv):
    if len(argv) != 2:
        raise SystemExit('uso: generar.py <carpeta-de-la-actividad>')
    actividad = argv[1].rstrip('/')
    raiz = raiz_del_repo()
    salida = os.path.join(raiz, actividad, 'flash')
    fuentes = [('microbitml.py', 'microbitml.py'),
               (os.path.join(actividad, 'main.py'), 'main.py')]

    for origen, _ in fuentes:
        if not os.path.exists(os.path.join(raiz, origen)):
            raise SystemExit('no encuentro %s' % os.path.join(raiz, origen))
    if not os.path.isdir(salida):
        os.makedirs(salida)

    antes = despues = 0
    for origen, destino in fuentes:
        src = open(os.path.join(raiz, origen)).read()
        chico = minificar(src)
        compile(chico, destino, 'exec')     # que no salga algo roto
        open(os.path.join(salida, destino), 'w').write(chico)
        antes += len(src)
        despues += len(chico)
        print('%-24s %6d -> %6d bytes  (-%.0f%%)'
              % (origen, len(src), len(chico),
                 100.0 * (len(src) - len(chico)) / len(src)))
    print('%-24s %6d -> %6d bytes  (-%.0f%%)'
          % ('TOTAL', antes, despues, 100.0 * (antes - despues) / antes))

    if despues > PRESUPUESTO:
        print('')
        print('  AVISO: %d bytes pasan el umbral conservador de %d.'
              % (despues, PRESUPUESTO))
        print('  Mira el indicador de espacio del editor, que es la unica')
        print('  cifra autoritativa, y revisa que el proyecto abierto no')
        print('  tenga archivos viejos: todos cuentan contra el mismo')
        print('  presupuesto aunque no se usen.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
