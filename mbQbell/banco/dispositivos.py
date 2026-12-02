"""El banco: arma dispositivos simulados y les corre el planificador.

Cada "dispositivo" es el main.py de la actividad ejecutado en un namespace
propio, asi que varios conviven en el mismo proceso con su estado separado,
hablandose por el bus de radio simulado.

Las fuentes se leen de donde viven en el repo, no se copian: el banco siempre
prueba el codigo actual. Con --flash prueba el par minificado de flash/, que
es el que realmente se sube al micro:bit.

Para adaptarlo a una actividad nueva alcanza con cambiar ACTIVIDAD.
"""
import os
import sys
import tempfile

import microbit
import radio

ACTIVIDAD = 'mbQbell'

BANCO = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(BANCO))

# El banco corta el loop final de main.py y lo reimplementa en correr().
# Si cambia el planificador, hay que cambiar las dos cosas.
ANCLA = 'while True:\n    ahora = running_time()'


def rutas(usar_flash=False):
    """(main.py, carpeta desde donde importar microbitml)."""
    if usar_flash:
        carpeta = os.path.join(RAIZ, ACTIVIDAD, 'flash')
        return os.path.join(carpeta, 'main.py'), carpeta
    return os.path.join(RAIZ, ACTIVIDAD, 'main.py'), RAIZ


def preparar(usar_flash=False):
    """Deja todo listo y devuelve el fuente de main.py sin su loop final."""
    camino, carpeta_mbml = rutas(usar_flash)
    if not os.path.exists(camino):
        raise SystemExit('no encuentro %s' % camino)
    # BANCO absoluto y primero, para que los simuladores ganen sobre los
    # modulos de verdad y sigan encontrandose despues del chdir de abajo:
    # un sys.path[0] relativo deja de servir al cambiar de directorio.
    if BANCO not in sys.path:
        sys.path.insert(0, BANCO)
    if carpeta_mbml not in sys.path:
        sys.path.append(carpeta_mbml)
    # ConfigManager escribe config.cfg en el directorio actual: que lo haga en
    # uno descartable y no en el repo.
    os.chdir(tempfile.mkdtemp(prefix='banco-'))
    fuente = open(camino).read()
    if ANCLA not in fuente:
        raise SystemExit('no encuentro el planificador en %s: cambio el '
                         'codigo y hay que actualizar ANCLA' % camino)
    return fuente[:fuente.index(ANCLA)]


def crear(cabeza, nombre, rol, grupo=1, **ajustes):
    """Un dispositivo con ese rol.

    En ajustes van constantes del modulo a pisar, por ejemplo
    crear(c, 'M1', 'M', MS_TURNO=500). Es lo que hace posible barrer
    configuraciones sin editar main.py.
    """
    microbit.ACTUAL[0] = nombre
    radio.BUZONES[nombre] = []
    ns = {'__name__': 'main'}
    exec(compile(cabeza, 'main.py', 'exec'), ns)
    ns['__dev__'] = nombre
    # print() es la consola serie del arbitro: se junta para verificarla.
    ns['SERIE'] = []
    ns['print'] = lambda *a: ns['SERIE'].append(' '.join(str(x) for x in a))
    for clave, valor in ajustes.items():
        if clave not in ns:
            raise KeyError('main.py no tiene una constante %r' % clave)
        ns[clave] = valor
    ns['config'].set('role', rol)
    ns['config'].set('grupo', grupo)
    ns['aplicar_config']()
    ns['estado'] = ns['nuevo_estado']()
    return ns


def correr(devs, ms, paso=10):
    """Adelanta el reloj y corre el planificador de cada dispositivo.

    Es la misma cuenta que el while True de main.py.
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
                    tarea[1](ns['estado'])

def reiniciar_bus():
    """Reloj a cero y buzones vacios: para empezar un escenario limpio."""
    microbit.CLOCK[0] = 0
    radio.BUZONES.clear()
