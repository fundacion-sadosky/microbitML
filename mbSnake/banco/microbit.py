"""Simulacion del modulo microbit, para correr una actividad en la PC.

Hay un solo modulo microbit pero varios dispositivos simulados, asi que todo
lo que es por-dispositivo (pantalla, botones, acelerometro) se indexa por
ACTUAL[0], que el banco va cambiando antes de correr las tareas de cada uno.
El reloj es falso y lo adelanta el banco: asi las pruebas son deterministas
y 400 turnos de juego tardan milisegundos.
"""

CLOCK = [0]         # milisegundos simulados desde el encendido
ACTUAL = ['dev']    # que dispositivo esta corriendo ahora


def running_time():
    return CLOCK[0]


def sleep(ms):
    CLOCK[0] += ms


class Image:
    HAPPY = 'HAPPY'
    SKULL = 'SKULL'
    CONFUSED = 'CONFUSED'
    ASLEEP = 'ASLEEP'

    def __init__(self, s=''):
        self.filas = [f for f in s.split(':') if f != '']
        if len(self.filas) != 5 or any(len(f) != 5 for f in self.filas):
            raise ValueError('imagen que no es 5x5: %r -> %r' % (s, self.filas))

    def __repr__(self):
        return 'Image(5x5)'


class _Display:
    def __init__(self):
        self.pix = {}
        self.img = {}
        self.historial = {}     # dev -> [(ms, lo que se mostro)]

    def clear(self):
        self.pix[ACTUAL[0]] = {}
        self.img[ACTUAL[0]] = None

    def set_pixel(self, x, y, brillo):
        assert 0 <= x < 5 and 0 <= y < 5, 'pixel fuera de pantalla: %r,%r' % (x, y)
        assert 0 <= brillo <= 9, 'brillo fuera de rango: %r' % brillo
        self.pix.setdefault(ACTUAL[0], {})[(x, y)] = brillo
        self.img[ACTUAL[0]] = None

    def show(self, v, wait=True):
        self.img[ACTUAL[0]] = v
        self.pix[ACTUAL[0]] = {}
        self.historial.setdefault(ACTUAL[0], []).append((CLOCK[0], v))

    def cuadro(self, dev):
        """Lo que se esta viendo en ese dispositivo: (pixeles, imagen)."""
        return dict(self.pix.get(dev, {})), self.img.get(dev)


display = _Display()


class _Boton:
    def __init__(self):
        self.pend = {}

    def apretar(self, dev, en=None):
        """Lo usa el banco, no existe en el hardware. `en` programa la
        pulsacion para un momento del reloj simulado: sirve para apretar
        mientras config_rg() tiene el control."""
        self.pend.setdefault(dev, []).append(CLOCK[0] if en is None else en)

    def was_pressed(self):
        cola = self.pend.get(ACTUAL[0], [])
        listas = [t for t in cola if t <= CLOCK[0]]
        if not listas:
            return False
        cola.remove(min(listas))        # latchea igual que el hardware
        return True

    def is_pressed(self):
        return False


button_a = _Boton()
button_b = _Boton()


class _Pin:
    """Pin por dispositivo, digital o tactil.

    El cable a GND es una lista de intervalos [desde, hasta) del reloj
    simulado: asi se puede programar un cable que se conecta, rebota y se
    suelta mientras config_rg() bloquea. Arranca suelto, asi que el modo
    configuracion no se dispara solo.

    Imita la trampa del hardware: read_digital() da 1 suelto SOLO si el
    pin tiene pull-up. is_touched() cambia el pin de modo y pierde el
    pull-up, y a partir de ahi un read_digital() sin set_pull() lee 0.
    """
    PULL_UP = 'up'
    PULL_DOWN = 'down'
    NO_PULL = 'no'

    def __init__(self):
        self.gnd = {}
        self.pull = {}

    def tocar(self, dev, desde=None, hasta=None):
        """Lo usa el banco: el cable a GND desde/hasta esos ms del reloj."""
        desde = CLOCK[0] if desde is None else desde
        hasta = float('inf') if hasta is None else hasta
        self.gnd.setdefault(dev, []).append((desde, hasta))

    def soltar(self, dev):
        self.gnd[dev] = [(d, min(h, CLOCK[0])) for d, h in self.gnd.get(dev, [])]

    def _a_gnd(self):
        return any(d <= CLOCK[0] < h for d, h in self.gnd.get(ACTUAL[0], []))

    def set_pull(self, valor):
        self.pull[ACTUAL[0]] = valor

    def read_digital(self):
        if self._a_gnd():
            return 0
        return 1 if self.pull.get(ACTUAL[0]) == self.PULL_UP else 0

    def is_touched(self):
        self.pull[ACTUAL[0]] = None     # cambio de modo: se va el pull-up
        return self._a_gnd()


pin1 = _Pin()
pin_logo = _Pin()


class _Acelerometro:
    def __init__(self):
        self.pend = {}

    def sacudir(self, dev):
        """Lo usa el banco, no existe en el hardware."""
        self.pend[dev] = True

    def was_gesture(self, gesto):
        dev = ACTUAL[0]
        v = self.pend.get(dev, False)
        self.pend[dev] = False
        return v


accelerometer = _Acelerometro()
