#
# mbSnake - la viborita repartida entre varias manos
# derivado del Snake de Tomate Ruso - https://github.com/INFOCNBA/snake
#
# v250821 original de Tomate Ruso / v250827 bug de puntaje / v251126 movemos
# la manzana / v261126 multijugador sobre microbitml
#
# Roles: D gira a su derecha, I gira a su izquierda, M mueve la manzana
# sacudiendo, S juega solo. Una sola partida espejada en todas las pantallas;
# M (o S) la calcula y la emite por radio. Puntaje y largo son cosas
# distintas: ver notas-de-diseno.md, que explica el juego, por que el
# sacudon es un canje y no un arma, y como se calibro.
#
# OJO al editar: el editor web guarda el fuente tal cual en el micro:bit, y
# hay ~30 KB para main.py mas microbitml.py. Los comentarios ocupan lugar.
#
# Licencia: [GPL v2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
# (C) Tomate Ruso
# (C) [Robotica - AITEC - CNBA](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica)
# (C) 2025 - [Fundacion Sadosky](https://fundacionsadosky.org.ar/)
#

from microbit import (display, button_a, button_b, pin1, accelerometer,
                      running_time, Image)
import random
import microbitml as mbml

ACTIVITY = "snake"          # 5 caracteres: es lo que mbml deja pasar

LADO = 5                    # la matriz de LEDs es de 5x5
CELDAS = LADO * LADO

PUNTOS_INICIAL = 3          # el puntaje arranca aca
TOPE_VICTORIA = 6           # ... y gana la vibora aca (el rol S no tiene tope)
LARGO_INICIAL = 3           # secciones de la vibora al empezar
LARGO_MINIMO = 1            # por corta que quede, siempre hay una cabeza
ACHIQUE_SACUDIDA = 2        # secciones que pierde la vibora por un sacudon
CASTIGO_MORDISCO = 1        # puntos que pierde la vibora por morderse
HAMBRE_TURNOS = 6           # turnos sin comer que le cuestan un punto (0 = sin hambre)
CASTIGO_HAMBRE = 1          # puntos que cuesta cada ciclo de hambre
TICKS_PUNTAJE = 1           # turnos que se muestra el puntaje cuando cambia.
                            # Ojo: se multiplica con HAMBRE_TURNOS. Con hambre
                            # cada 6 turnos y destello de 2, el tablero pasaba
                            # un tercio del tiempo tapado por un numero.

# Despues de sacudir, M queda inhibido turnos = BASE + K * distancia a la
# cabeza: el sacudon frivolo desde lejos sale caro. BASE es el piso, y el
# piso es lo que regula (ver notas-de-diseno.md para las mediciones).
BACKOFF_BASE = 4
BACKOFF_K = 1

# Inhibir y cegar son dos relojes distintos: inhibir balancea, cegar es el
# recurso social. CEGUERA_MAX = 0 ciega toda la inhibicion (54% de la
# partida en blanco, medido: no se juega).
CEGUERA_MAX = 1

# Cadencias del planificador, en milisegundos
MS_RADIO = 20               # drenar la cola de la radio
MS_ENTRADAS = 50            # botones y acelerometro
MS_CONFIG = 200             # pin1 + A/B para cambiar rol y grupo
MS_TURNO = 750              # un paso de la vibora
MS_PANTALLA = 100           # redibujar

PROFUNDIDAD_COLA = 10       # igual al queue= que configura mbml
REENVIOS = 3                # veces que se repite una intencion de giro

BRILLO_CUERPO = 3
BRILLO_CABEZA = 6
BRILLO_MANZANA = 9

# Una sola vez, no dentro del loop: son 16 KB de RAM.
CEGUERA = Image('99999:99999:99999:99999:99999')

# Rumbos en orden HORARIO: girar a la derecha es +1 y a la izquierda -1,
# modulo 4. La misma cuenta que hacian los if-elif del original.
RUMBOS = ((0, -1), (1, 0), (0, 1), (-1, 0))     # arriba, derecha, abajo, izq
DERECHA = 1
IZQUIERDA = -1

ROLES = ['S', 'D', 'I', 'M']    # S primero: recien flasheado, se puede jugar solo

# La asimetria vive en esta tabla y no desparramada por el programa.
#                autoridad  gira_local  acepta_giros  envia_giros  manzana  tope
CAPACIDADES = {
    'S':        (True,      True,       False,        False,       False,   0),
    'D':        (False,     False,      False,        True,        False,   0),
    'I':        (False,     False,      False,        True,        False,   0),
    'M':        (True,      False,      True,         False,       True,    TOPE_VICTORIA),
}

SENTIDO_DEL_ROL = {'D': DERECHA, 'I': IZQUIERDA}


# ------------------------------------------------------------- el estado
#
# El juego vive en UN diccionario que las funciones reciben como parametro;
# lo que este dispositivo puede hacer vive en otro, "yo". Ninguna funcion
# declara "global", porque mutar claves de un diccionario no es reasignar
# su nombre: esa diferencia es el tema de la clase.

yo = {}


def nuevo_juego():
    medio = LADO // 2
    j = {
        'cola': [(medio, medio + 2), (medio, medio + 1), (medio, medio)],
        'puntos': PUNTOS_INICIAL,   # quien va ganando
        'largo': LARGO_INICIAL,     # secciones de la vibora: NO es el puntaje
        'rumbo': 0,                 # indice en RUMBOS
        'manzana': None,
        'estado': 'J',              # J=jugando  V=gano vibora  M=gano manzana
        'hambre': 0,                # turnos que lleva sin comer
        'inhibido': 0,              # turnos sin poder sacudir (balancea)
        'ceguera': 0,               # turnos con la pantalla cegada (social)
        'flash': 0,                 # turnos que falta mostrar el puntaje
        'flash_on': False,          # ya lo mande a la pantalla?
        'cuadro': None,             # lo ultimo que hay que dibujar
        'conflicto': False,         # dos autoridades en el mismo grupo
        'vistos': {},               # ultimo giro atendido, por rol
        'contador': 0,              # numero de las intenciones que mando yo
        'reenvios': 0,              # cuantas veces falta repetir la ultima
    }
    j['manzana'] = celda_libre(j)
    anotar_cuadro(j)
    return j


def celda_libre(j):
    """Acotado: 25 pasos, siempre. El original reintentaba al azar hasta
    acertar, y con el tablero lleno eso no termina nunca."""
    ocupadas = set(j['cola'])
    libres = [(i % LADO, i // LADO) for i in range(CELDAS)
              if (i % LADO, i // LADO) not in ocupadas]
    if not libres:
        return None
    return random.choice(libres)


def distancia(a, b):
    """Manhattan sobre el toro: cruzar el borde es gratis, asi que el
    maximo en 5x5 no es 8 sino 4."""
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return min(dx, LADO - dx) + min(dy, LADO - dy)


def recortar(j):
    while len(j['cola']) > j['largo']:
        j['cola'].pop(0)


def anotar_cuadro(j):
    """El cuerpo como 25 bits, cabeza y manzana como numero de celda. Es
    tambien lo que viaja por radio."""
    bits = 0
    for (x, y) in j['cola']:
        bits |= 1 << (y * LADO + x)
    cabeza = j['cola'][-1] if j['cola'] else (0, 0)
    manzana = j['manzana'] if j['manzana'] else (0, 0)
    j['cuadro'] = (bits,
                   cabeza[1] * LADO + cabeza[0],
                   manzana[1] * LADO + manzana[0],
                   j['estado'],
                   j['puntos'],
                   j['flash'])


# ---------------------------------------------------------------- el juego

def girar(j, sentido):
    if j['estado'] == 'J':
        j['rumbo'] = (j['rumbo'] + sentido) % len(RUMBOS)


def sumar_puntos(j, delta):
    """Lo UNICO que decide la partida. El sacudon no pasa por aca."""
    j['puntos'] += delta
    j['flash'] = TICKS_PUNTAJE          # que se vea, en las tres pantallas
    if j['puntos'] <= 0:
        j['puntos'] = 0
        j['estado'] = 'M'
    elif yo['tope'] and j['puntos'] >= yo['tope']:
        j['estado'] = 'V'


def achicar_cola(j, cuanto):
    """Acorta la vibora sin tocar el puntaje. Para D e I es un alivio y no
    un castigo: mas corta se pilotea mejor y se muerde menos."""
    j['largo'] -= cuanto
    if j['largo'] < LARGO_MINIMO:
        j['largo'] = LARGO_MINIMO
    recortar(j)


def mover_manzana(j):
    """Solo el rol M, y solo si no esta inhibido."""
    if j['estado'] != 'J' or j['inhibido'] > 0:
        return
    costo = BACKOFF_BASE + BACKOFF_K * distancia(j['manzana'], j['cola'][-1])
    destino = celda_libre(j)
    if destino is None:
        return
    j['manzana'] = destino
    achicar_cola(j, ACHIQUE_SACUDIDA)   # el puntaje NO se toca
    j['inhibido'] = costo
    j['ceguera'] = min(costo, CEGUERA_MAX) if CEGUERA_MAX else costo


def avanzar(j):
    """Un paso de la vibora. Lo corre SOLO la autoridad."""
    if j['inhibido'] > 0:
        j['inhibido'] -= 1
    if j['ceguera'] > 0:
        j['ceguera'] -= 1
    if j['flash'] > 0:
        j['flash'] -= 1
    if j['estado'] != 'J':
        return

    dx, dy = RUMBOS[j['rumbo']]
    x, y = j['cola'][-1]
    cabeza = ((x + dx) % LADO, (y + dy) % LADO)     # la pared envuelve

    j['cola'].append(cabeza)
    recortar(j)                 # la cola se libera ANTES de mirar colisiones,
    cuerpo = j['cola'][:-1]     # como en el original: entrar donde la cola se
                                # esta yendo, es legal

    comio = cabeza == j['manzana']
    if comio:
        j['largo'] += 1
        j['hambre'] = 0
        sumar_puntos(j, +1)
        if j['largo'] >= CELDAS:
            j['estado'] = 'V'           # lleno la pantalla (rol S, sin tope)
        if j['estado'] == 'J':
            j['manzana'] = celda_libre(j)
            if j['manzana'] is None:    # red de seguridad: no deberia pasar,
                j['estado'] = 'V'       # porque la cola todavia no crecio
    elif cabeza in cuerpo:
        sumar_puntos(j, -CASTIGO_MORDISCO)

    # El HAMBRE es la via de victoria de M: el sacudon no quita puntos,
    # pero deja este reloj corriendo. El turno en que comio no cuenta como
    # turno sin comer, de ahi el "not comio".
    if j['estado'] == 'J' and HAMBRE_TURNOS and not comio:
        j['hambre'] += 1
        if j['hambre'] >= HAMBRE_TURNOS:
            j['hambre'] = 0
            sumar_puntos(j, -CASTIGO_HAMBRE)


def reiniciar(j):
    nuevo = nuevo_juego()
    for clave in ('cola', 'puntos', 'largo', 'rumbo', 'manzana', 'estado',
                  'hambre', 'inhibido', 'ceguera', 'flash'):
        j[clave] = nuevo[clave]
    j['vistos'] = {}
    anotar_cuadro(j)


# ---------------------------------------------------------------- las tareas

def bombear_radio(j):
    """Acotado a la profundidad de la cola, y no "hasta que no venga nada":
    mbml devuelve lo mismo con la cola vacia que con un paquete de otro
    grupo, y cortar al primer descarte dejaria los nuestros adentro."""
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive()
        if not m.valid:
            continue

        if m.name == 'EST':
            if yo['autoridad']:
                j['conflicto'] = True       # otro se cree autoridad aca
            elif len(m.valores) >= 6:
                j['cuadro'] = (int(m.valores[0], 16),
                               int(m.valores[1]),
                               int(m.valores[2]),
                               m.valores[3],
                               int(m.valores[4]),
                               int(m.valores[5]))

        elif m.name == 'GIR':
            if yo['autoridad'] and yo['acepta_giros'] and m.rol in SENTIDO_DEL_ROL:
                if m.valores and j['vistos'].get(m.rol) != m.valores[0]:
                    j['vistos'][m.rol] = m.valores[0]
                    girar(j, SENTIDO_DEL_ROL[m.rol])

        elif m.name == 'REI':
            if yo['autoridad'] and j['estado'] != 'J':
                reiniciar(j)


def leer_entradas(j):
    if config.en_config(pin1):
        return                      # los botones son de atender_config ahora

    a = button_a.was_pressed()
    b = button_b.was_pressed()

    if j['cuadro'] and j['cuadro'][3] != 'J':
        if a or b:                  # terminada la partida, cualquiera pide revancha
            if yo['autoridad']:
                reiniciar(j)
            else:
                radio.send("REI")
        return

    if yo['gira_local']:            # rol S: los dos giros en una sola mano
        if a:
            girar(j, IZQUIERDA)
        if b:
            girar(j, DERECHA)

    if yo['envia_giros'] and (a or b):      # roles D e I: un giro, y es un pedido
        j['contador'] = (j['contador'] + 1) % 100
        j['reenvios'] = REENVIOS

    if j['reenvios'] > 0:
        # Mismo numero en los tres envios: si uno se pierde llega el
        # siguiente, y si llegan los tres gira una sola vez. Idempotencia
        # en lugar de acuse de recibo.
        j['reenvios'] -= 1
        radio.send("GIR", j['contador'])

    if yo['manzana'] and accelerometer.was_gesture('shake'):
        mover_manzana(j)


def atender_config(j):
    if config.config_rg(pin1, button_a, button_b, mostrar_config):
        aplicar_config()            # config_rg ya guardo en flash
        j['conflicto'] = False      # con el rol nuevo, el conflicto puede no estar


def paso_del_juego(j):
    if not yo['autoridad']:
        return
    avanzar(j)
    anotar_cuadro(j)                # el cuadro SIEMPRE refleja el estado,
    bits, cabeza, manzana, estado, puntos, flash = j['cuadro']
    radio.send("EST", '{:07x}'.format(bits), cabeza, manzana, estado,
               puntos, flash, packed=True)


def renderizar(j):
    if j['conflicto']:
        display.show(Image.CONFUSED)    # dos autoridades: hay que reconfigurar
        return
    if yo['manzana'] and j['ceguera'] > 0:
        display.show(CEGUERA)           # el manzano se recarga: anda a
        return                          # preguntarles donde esta la vibora
    if j['cuadro'] is None:
        display.show(Image.ASLEEP)      # esperando a la autoridad
        return

    bits, cabeza, manzana, estado, puntos, flash = j['cuadro']
    if estado == 'V':
        display.show(Image.HAPPY)
        return
    if estado == 'M':
        display.show(Image.SKULL)
        return

    if flash > 0:
        # Una sola vez (no a cada pasada) y con wait=False, para no
        # bloquear el planificador.
        if not j['flash_on']:
            display.show(str(puntos), wait=False)
            j['flash_on'] = True
        return
    j['flash_on'] = False

    display.clear()
    for i in range(CELDAS):
        if bits >> i & 1:
            display.set_pixel(i % LADO, i // LADO, BRILLO_CUERPO)
    display.set_pixel(manzana % LADO, manzana // LADO, BRILLO_MANZANA)
    display.set_pixel(cabeza % LADO, cabeza // LADO, BRILLO_CABEZA)


# ---------------------------------------------------------------- arranque

def mostrar_config():
    # Dos caracteres: show() les pone 400 ms a cada uno. Es el unico lugar
    # donde bloquear esta bien: config_rg ya bloquea, y el que configura no
    # esta jugando.
    display.show(str(config.get('role')) + str(config.get('grupo')))


def aplicar_config():
    """Se vuelve a llamar cada vez que cambia el rol, en caliente."""
    rol = config.get('role')
    if rol not in ROLES:            # quedo una config de otra actividad
        rol = ROLES[0]
        config.set('role', rol)
        config.save()
    (yo['autoridad'], yo['gira_local'], yo['acepta_giros'],
     yo['envia_giros'], yo['manzana'], yo['tope']) = CAPACIDADES[rol]
    radio.configure(group=config.get('grupo'), role=rol)


config = mbml.ConfigManager(roles=ROLES, grupos_max=9, grupos_min=1)
config.load()
radio = mbml.Radio(activity=ACTIVITY, channel=0)
aplicar_config()

juego = nuevo_juego()
if not yo['autoridad']:
    juego['cuadro'] = None          # no inventa nada: espera a la autoridad

#           cada (ms)      tarea            ultima vez
tareas = [[MS_RADIO,    bombear_radio,   0],
          [MS_ENTRADAS, leer_entradas,   0],
          [MS_CONFIG,   atender_config,  0],
          [MS_TURNO,    paso_del_juego,  0],
          [MS_PANTALLA, renderizar,      0]]

# El planificador cooperativo: cada tarea corre cuando paso su periodo y,
# como ninguna bloquea, todas llegan a horario. Sumar el periodo (en vez de
# reasignar "ahora") evita que el reloj del juego se atrase.
while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora            # venia muy atrasada: resincroniza
            tarea[1](juego)
