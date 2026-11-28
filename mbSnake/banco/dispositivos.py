"""El banco: arma dispositivos simulados y les corre el planificador.

Cada "dispositivo" es el main.py de mbSnake ejecutado en un namespace
propio, asi que varios conviven en el mismo proceso con su estado separado,
hablandose por el bus de radio simulado.

Las fuentes se leen de donde viven en el repo, no se copian: el banco
siempre prueba el codigo actual. Con --flash prueba el par minificado de
mbSnake/flash/, que es el que realmente se sube al micro:bit.
"""
import os
import sys
import tempfile

import microbit
import radio

BANCO = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(BANCO))

ANCLA = 'while True:\n    ahora = running_time()'


def rutas(usar_flash=False):
    """(main.py, carpeta desde donde importar microbitml)."""
    if usar_flash:
        carpeta = os.path.join(RAIZ, 'mbSnake', 'flash')
        return os.path.join(carpeta, 'main.py'), carpeta
    return os.path.join(RAIZ, 'mbSnake', 'main.py'), RAIZ


def preparar(usar_flash=False):
    """Deja todo listo y devuelve el fuente de main.py sin su loop final.

    El loop se corta porque es infinito: el banco lo reimplementa en
    correr(), que es la unica copia de la logica del planificador que no
    esta en main.py.
    """
    camino, carpeta_mbml = rutas(usar_flash)
    if not os.path.exists(camino):
        raise SystemExit('no encuentro %s' % camino)
    if carpeta_mbml not in sys.path:
        sys.path.append(carpeta_mbml)       # los stubs ganan: BANCO va primero
    # ConfigManager escribe config.cfg en el directorio actual: que lo haga
    # en uno descartable y no en el repo.
    os.chdir(tempfile.mkdtemp(prefix='mbsnake-banco-'))
    fuente = open(camino).read()
    if ANCLA not in fuente:
        raise SystemExit('no encuentro el planificador en %s: cambio el '
                         'codigo y hay que actualizar ANCLA' % camino)
    return fuente[:fuente.index(ANCLA)]


def crear(cabeza, nombre, rol, grupo=1, **ajustes):
    """Un dispositivo con ese rol. En ajustes van constantes a pisar, por
    ejemplo crear(c, 'M1', 'M', BACKOFF_BASE=0)."""
    microbit.ACTUAL[0] = nombre
    radio.BUZONES[nombre] = []
    ns = {'__name__': 'main'}
    exec(compile(cabeza, 'main.py', 'exec'), ns)
    ns['__dev__'] = nombre
    for clave, valor in ajustes.items():
        if clave not in ns:
            raise KeyError('main.py no tiene una constante %r' % clave)
        ns[clave] = valor
    ns['config'].set('role', rol)
    ns['config'].set('grupo', grupo)
    ns['aplicar_config']()
    ns['juego'] = ns['nuevo_juego']()
    if not ns['yo']['autoridad']:
        ns['juego']['cuadro'] = None
    return ns


def correr(devs, ms, paso=10):
    """Adelanta el reloj y corre el planificador de cada dispositivo.

    Es la misma cuenta que el while True de main.py. Si ese cambia, esto
    tambien.
    """
    fin = microbit.CLOCK[0] + ms
    while microbit.CLOCK[0] < fin:
        microbit.CLOCK[0] += paso
        for ns in devs:
            microbit.ACTUAL[0] = ns['__dev__']
            ahora = microbit.running_time()
            for tarea in ns['tareas']:
                if ahora - tarea[2] >= tarea[0]:
                    tarea[2] += tarea[0]
                    if ahora - tarea[2] >= tarea[0]:
                        tarea[2] = ahora
                    tarea[1](ns['juego'])


def reiniciar_bus():
    microbit.CLOCK[0] = 0
    radio.BUZONES.clear()


def pilotear(ns, j, devs, hacia_la_manzana=True, destreza=1.0, azar=None):
    """Aprieta los botones como lo harian jugadores que persiguen la
    manzana. Sirve para los barridos de balance, no para las pruebas de
    comportamiento."""
    import random as _r
    rnd = azar or _r
    cab = j['cola'][-1] if j['cola'] else (0, 0)
    mz = j['manzana'] or (0, 0)
    dx, dy = ns['RUMBOS'][j['rumbo']]
    ddx = (mz[0] - cab[0] + 7) % 5 - 2
    ddy = (mz[1] - cab[1] + 7) % 5 - 2
    quiere = (1 if ddx > 0 else -1 if ddx < 0 else 0,
              1 if ddy > 0 else -1 if ddy < 0 else 0)
    if (dx, dy) != (quiere[0], 0) and (dx, dy) != (0, quiere[1]):
        if rnd.random() < destreza:
            manos = [d['__dev__'] for d in devs if d['yo']['envia_giros']]
            if manos:
                microbit.button_a.apretar(rnd.choice(manos))
            else:
                boton = microbit.button_a if rnd.random() < .5 else microbit.button_b
                boton.apretar(ns['__dev__'])
