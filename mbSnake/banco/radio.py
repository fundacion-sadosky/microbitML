"""Simulacion del modulo radio: un bus compartido con un buzon por
dispositivo.

Verifica dos cosas que en el hardware son limites reales y silenciosos:
que ningun payload pase de 64 bytes (el length= que configura mbml) y que
ningun buzon pase de 10 mensajes (el queue=). Si el codigo bajo prueba no
drena la cola a tiempo, el banco lo grita en vez de perder paquetes como
haria el hardware.
"""
import microbit

BUZONES = {}        # dispositivo -> lista de payloads pendientes
MAXLEN = [0]        # el payload mas largo que se vio
LARGO_MAXIMO = 64
COLA_MAXIMA = 10


def on():
    pass


def off():
    pass


def config(**kw):
    pass


def send(s):
    MAXLEN[0] = max(MAXLEN[0], len(s))
    assert len(s) <= LARGO_MAXIMO, \
        'payload de %d bytes, pasa de %d: %r' % (len(s), LARGO_MAXIMO, s)
    emisor = microbit.ACTUAL[0]
    for dev, buzon in BUZONES.items():
        if dev != emisor:
            buzon.append(s)
            assert len(buzon) <= COLA_MAXIMA, \
                'se desbordo la cola de %s (%d mensajes sin leer)' % (dev, len(buzon))


def receive():
    buzon = BUZONES.setdefault(microbit.ACTUAL[0], [])
    if not buzon:
        return None
    return buzon.pop(0)
