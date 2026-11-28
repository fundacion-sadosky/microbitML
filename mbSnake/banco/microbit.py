"""Simulacion del modulo microbit, para correr mbSnake en la PC.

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

    def cuadro(self, dev):
        """Lo que se esta viendo en ese dispositivo: (pixeles, imagen)."""
        return dict(self.pix.get(dev, {})), self.img.get(dev)


display = _Display()


class _Boton:
    def __init__(self):
        self.pend = {}

    def apretar(self, dev):
        """Lo usa el banco, no existe en el hardware."""
        self.pend[dev] = True

    def was_pressed(self):
        dev = ACTUAL[0]
        v = self.pend.get(dev, False)
        self.pend[dev] = False      # latchea igual que el hardware
        return v

    def is_pressed(self):
        return False


button_a = _Boton()
button_b = _Boton()


class _Pin:
    def is_touched(self):
        return False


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
