#!/usr/bin/env python3
"""Genera la version para flashear: el mismo codigo sin comentarios ni
docstrings ni lineas en blanco.

El editor de python.microbit.org guarda el fuente TAL CUAL en el sistema de
archivos del micro:bit, y hay unos 30 KB para main.py mas microbitml.py
juntos. Los comentarios -que son la mitad del valor del repo para quien lee-
no le sirven de nada al dispositivo y no entran.

Los archivos con comentarios siguen siendo los maestros: se editan esos.
Esta herramienta produce los de mbSnake/flash/, que son los que se suben al
editor web (con esos mismos nombres: main.py y microbitml.py).

Uso, desde la raiz del repo:   python3 mbSnake/flash/generar.py
"""
import ast
import io
import os
import tokenize

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALIDA = os.path.join(RAIZ, 'mbSnake', 'flash')
FUENTES = [('microbitml.py', 'microbitml.py'),
           (os.path.join('mbSnake', 'main.py'), 'main.py')]

# Resultados de probar a mano, en el editor web, a generar el .hex con
# distintas combinaciones de los dos .py. El limite real del editor esta
# en algun lugar ENTRE estos dos numeros, sin tocarlos.
FuncaNoInfimo = 23037   # menor total de bytes que NO funcionaron
FuncaSiSupremo  = 16904 # mayor total de bytes que SI funcionaron

# OJO con la precision de este experimento: el sistema de archivos del
# micro:bit guarda cada archivo en bloques, asi que lo que consume no es el
# total de bytes del fuente sino la suma de bloques redondeados hacia arriba,
# uno por archivo. Dos combinaciones con el MISMO total pueden ocupar
# distinto, segun como se reparta entre los dos .py. Por eso no tiene sentido
# acotar el limite mas fino que un bloque (~128 bytes), y por eso conviene
# variar un solo archivo por vez dejando el otro fijo.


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
            for n in range(primero.lineno, primero.end_lineno + 1):
                fuera.add(n)
    return fuera


def rangos_de_comentario(src):
    """{linea: [(col_ini, col_fin), ...]} de los tokens COMMENT. Se usa
    tokenize y no una busqueda de '#' para no romper un '#' dentro de un
    string."""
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


def _bisecciones(ancho, precision):
    """Cuantas pruebas mas hacen falta para acotar el limite a +-precision."""
    n = 0
    while ancho > precision:
        ancho //= 2
        n += 1
    return n


def informar_rango(total):
    """Dice si este total aporta informacion nueva sobre donde esta el
    limite del editor, y cual seria el tamaño mas util para probar."""
    print('')
    if FuncaSiSupremo >= FuncaNoInfimo:
        print('  Los dos valores anotados se contradicen: %d SI funciono pero'
              % FuncaSiSupremo)
        print('  %d es el menor que NO funciono. Revisar las anotaciones.'
              % FuncaNoInfimo)
        return

    candidatos = FuncaNoInfimo - FuncaSiSupremo - 1
    medio = (FuncaSiSupremo + FuncaNoInfimo) // 2
    print('  limite del editor:  %d SI  <  LIMITE  <=  %d NO   (%d candidatos)'
          % (FuncaSiSupremo, FuncaNoInfimo, candidatos))

    if total <= FuncaSiSupremo:
        print('  este total (%d) ENTRA: ya probaste %d, que es mayor.'
              % (total, FuncaSiSupremo))
        print('  NO afina el rango. Para afinarlo hay que probar algo'
              ' entre %d y %d,' % (FuncaSiSupremo + 1, FuncaNoInfimo - 1))
        print('  y lo mas informativo es el punto medio: %d bytes'
              ' (son %d mas que ahora).' % (medio, medio - total))
    elif total >= FuncaNoInfimo:
        print('  este total (%d) NO entra: ya probaste %d, que es menor'
              ' y ya fallaba.' % (total, FuncaNoInfimo))
        print('  NO afina el rango, y el editor va a rechazarlo. Hay que'
              ' sacar al menos')
        print('  %d bytes para que la prueba aporte algo, y %d para'
              ' llegar al punto medio.'
              % (total - FuncaNoInfimo + 1, total - medio))
    else:
        si_entra = FuncaNoInfimo - total - 1
        si_falla = total - FuncaSiSupremo - 1
        peor = max(si_entra, si_falla)
        print('  este total (%d) SIRVE: cae dentro del rango sin explorar.'
              % total)
        print('  Proba a generar el .hex y anota el resultado:')
        print('    si SI genera   ->  FuncaSiSupremo  = %d   (quedan %d'
              ' candidatos)' % (total, si_entra))
        print('    si NO genera   ->  FuncaNoInfimo = %d   (quedan %d'
              ' candidatos)' % (total, si_falla))
        if peor * 4 > candidatos * 3:
            print('  Es una prueba floja: esta pegada a un borde. El punto'
                  ' medio (%d, %+d bytes)' % (medio, medio - total))
            print('  dejaria a lo sumo %d candidatos en vez de %d.'
                  % (candidatos // 2, peor))
        else:
            print('  Buena prueba: deja a lo sumo %d candidatos de los %d'
                  ' de ahora.' % (peor, candidatos))

    faltan = _bisecciones(candidatos, 128)
    print('  Bisecando desde el punto medio, %d prueba%s mas acotan el'
          ' limite a +-128 bytes.' % (faltan, '' if faltan == 1 else 's'))
    print('  OJO: agregar comentarios a los maestros NO cambia este total,'
          ' porque se')
    print('  recortan. Para probar un tamaño mayor hay que agregar codigo'
          ' de verdad.')


if __name__ == '__main__':
    if not os.path.isdir(SALIDA):
        os.makedirs(SALIDA)
    total_antes = total_despues = 0
    for origen, destino in FUENTES:
        src = open(os.path.join(RAIZ, origen)).read()
        chico = minificar(src)
        compile(chico, destino, 'exec')          # que no salga algo roto
        open(os.path.join(SALIDA, destino), 'w').write(chico)
        total_antes += len(src)
        total_despues += len(chico)
        print('%-20s %6d -> %6d bytes  (-%.0f%%)'
              % (origen, len(src), len(chico),
                 100.0 * (len(src) - len(chico)) / len(src)))
    print('%-20s %6d -> %6d bytes  (-%.0f%%)'
          % ('TOTAL', total_antes, total_despues,
             100.0 * (total_antes - total_despues) / total_antes))
    informar_rango(total_despues)
