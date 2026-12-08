#
# mbQbell - el juego CHSH: dos equipos, uno clasico y uno cuantico
#
# Roles: R arbitra (sortea x e y, hace de fuente del par entrelazado,
# puntua y cuenta las novedades por la consola serie); A Alicia y B Beto son
# el equipo cuantico (eligen con los botones el angulo con que miden su
# qubit, y sacudiendo miden); C Carla y D Daniel son el equipo clasico
# (eligen con los botones, A = 0 y B = 1, y sacudiendo contestan). Ganan la
# ronda si x AND y == a XOR b. Clasico: 75% como maximo. Cuantico:
# cos^2(pi/8) ~ 85%. Por que el arbitro tiene que ver los dos angulos, y que
# discutir despues: notas-de-diseno.md.
#
# OJO al editar: el editor web guarda el fuente tal cual en el micro:bit, y
# hay ~30 KB para main.py mas microbitml.py. Los comentarios ocupan lugar.
#
# Licencia: [GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)
# (C) 2026 - [Fundacion Sadosky](https://fundacionsadosky.org.ar/)
# Idea de la visualizacion por angulos: Galih Laras Prakoso, "Quantum
# Computing: How to Intuitively Understand The CHSH Game" (2024).
#

from microbit import (display, button_a, button_b, pin1, accelerometer,
                      running_time, Image)
import math
import random
import microbitml as mbml

ACTIVITY = "qbell"          # 5 caracteres: es lo que mbml deja pasar

# --- los angulos del equipo cuantico ------------------------------------
# Los dos angulos de medicion, en GRADOS, que cada uno elige con los botones.
# La estrategia ganadora es boton A si el bit es 0 y boton B si es 1, pero
# eso lo tienen que descubrir (o decidir) los jugadores.
#             boton A  boton B
ANGULOS = {'A': (0.0, 45.0),        # Alicia: 0 y pi/4
           'B': (22.5, -22.5)}      # Beto: pi/8 y -pi/8
# Con el par |00>+|11>, P(a == b) = cos^2(alfa - beta). Probar (0, 0) y
# (0, 0): miden siempre igual y el equipo cuantico cae al 75% clasico.

# Como se ve cada angulo: la columna es el eje, la linea es la medicion. El
# dibujo muestra el DOBLE del angulo (0, 45, 90 y -45 grados), como en la
# esfera de Bloch, donde dos mediciones opuestas quedan enfrentadas.
MIDE_0 = '90000:90000:90000:90000:90000'
MIDE_PI_8 = '90009:90090:90900:99000:90000'
MIDE_MENOS_PI_8 = '90009:09009:00909:00099:00009'
MIDE_PI_4 = '90000:90000:90000:90000:99999'
DIBUJOS = {0.0: MIDE_0, 22.5: MIDE_PI_8, -22.5: MIDE_MENOS_PI_8,
           45.0: MIDE_PI_4}         # un angulo sin dibujo muestra 0 o 1

# --- el arbitro -----------------------------------------------------------
# El boton B del arbitro recorre estas cadencias de ronda automatica.
# None = manual (una ronda por cada boton A). Los jugadores tienen que leer
# su bit, elegir y sacudir: menos de 4 segundos es apurarlos.
CADENCIAS = (None, 8000, 4000)
REENVIOS = 3                # cada mensaje sale 3 veces: si uno se pierde...
MS_ALTERNA = 600            # el bit y lo elegido, alternados en la pantalla
BRILLO_ELECCION = 5         # lo elegido por el jugador clasico, sin mandar
BRILLO_RESPUESTA = 3        # brillante: lo que te tocaron; tenue: lo que diste

# --- cadencias del planificador, en milisegundos -------------------------
MS_RADIO = 20               # drenar la cola de la radio
MS_ENTRADAS = 50            # botones y acelerometro
MS_CONFIG = 200             # pin1 + A/B para cambiar rol y grupo
MS_EMISION = 40             # mandar lo pendiente
MS_PASO = 100               # el arbitro mira si toca ronda automatica
MS_PANTALLA = 100           # redibujar

PROFUNDIDAD_COLA = 10       # igual al queue= que configura mbml

# --- roles ----------------------------------------------------------------
# R primero: es el que queda al flashear, y solo ya muestra el puntaje. Si
# quedan dos arbitros en un grupo, al arrancar una ronda el otro la oye y
# muestra CONFUSED: la pantalla misma pide que lo reconfiguren.
ROLES = ['R', 'A', 'B', 'C', 'D']

# cuantico: los botones eligen un angulo y sacudir mide; si no, los
# botones eligen el bit y sacudir lo contesta.
#                arbitro  lado  cuantico
CAPACIDADES = {
    'R':        (True,    '',   False),
    'A':        (False,   'X',  True),
    'B':        (False,   'Y',  True),
    'C':        (False,   'X',  False),
    'D':        (False,   'Y',  False),
}

# Los equipos, como los ve el arbitro: nombre, quien recibe x, quien y.
EQUIPOS = (('cuantico', 'A', 'B'), ('clasico', 'C', 'D'))

# Los digitos 0 y 1, dibujados a mano: display.show('0') bloquea 400 ms.
DIGITOS = ('09990:90009:90009:90009:09990',
           '00900:09900:00900:00900:09990')

yo = {}


# ------------------------------------------------------------- el estado

def nuevo_estado():
    return {
        # jugadores y arbitro
        # El arbitro arranca al azar (ver nueva_ronda); el jugador en -1,
        # que no es ninguna ronda.
        'ronda': random.randrange(1000) if yo.get('arbitro') else -1,
        'pendientes': [],        # [nombre, valores, veces que faltan]
        'mostrando': None,       # lo ultimo que se mando a la pantalla
        # jugadores
        'entrada': None,         # el bit que me toco en esta ronda
        'eleccion': None,        # 0 = boton A, 1 = boton B; cambia hasta sacudir
        'enviado': False,        # ya sacudi: la eleccion quedo firme
        'salida': None,          # el bit que conteste
        # arbitro
        'activa': False,
        'x': 0, 'y': 0,
        'angulos': {},           # rol -> angulo que pidio medir
        'medidas': None,         # (a, b) que salieron del par
        'respuestas': {},        # rol -> bit que contesto
        'cerrado': {},           # equipo -> ya puntuo esta ronda
        'puntos': {'cuantico': [0, 0], 'clasico': [0, 0]},  # ganadas, jugadas
        'cadencia': 0,           # indice en CADENCIAS
        'proxima': 0,            # cuando arranca la proxima ronda automatica
        'conflicto': False,      # otro arbitro en mi grupo
    }


# ------------------------------------------------------- lo que llega

def entero(s, minimo, maximo):
    try:
        v = int(s)
    except Exception:
        return None
    return v if minimo <= v <= maximo else None


def bit(s):
    return int(s) if s in ('0', '1') else None


def angulo(s):
    try:
        v = float(s)
    except Exception:
        return None
    # nan e inf no pasan ninguna comparacion: este if los descarta tambien
    return v if -360 <= v <= 360 else None


def encolar(e, nombre, *valores):
    e['pendientes'].append([nombre, valores, REENVIOS])


def bombear_radio(e):
    """Drena la cola acotado: valid=False tambien es "de otro grupo"."""
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive()
        if not m.valid:
            continue            # continue, NO break
        # m es el MISMO objeto en cada vuelta: se usa aca y no se guarda.
        if yo['arbitro']:
            atender_arbitro(e, m.name, m.rol, m.valores)
        else:
            atender_jugador(e, m.name, m.rol, m.valores)


def atender_jugador(e, nombre, rol, v):
    if rol != 'R' or len(v) != 3:
        return                  # solo el arbitro pregunta y entrega qubits
    ronda = entero(v[0], 0, 999)
    b = bit(v[2])
    if ronda is None or b is None:
        return
    if nombre == 'IN' and v[1] == yo['lado'] and ronda != e['ronda']:
        # La radio es difusion: el paquete de mi companero tambien me llega.
        # Lo que lo hace privado es este v[1] == yo['lado'], nada mas.
        e['ronda'] = ronda
        e['entrada'] = b
        e['eleccion'] = None
        e['enviado'] = False
        e['salida'] = None
        e['pendientes'] = []    # lo de la ronda anterior ya no importa
    elif (nombre == 'OUT' and yo['cuantico'] and e['enviado']
          and ronda == e['ronda'] and v[1] == config.get('role')
          and e['salida'] is None):
        contestar(e, b)


def contestar(e, b):
    e['salida'] = b
    encolar(e, 'RES', e['ronda'], b)


def atender_arbitro(e, nombre, rol, v):
    if nombre in ('IN', 'OUT'):
        if rol == 'R':
            e['conflicto'] = True   # otro arbitro en mi grupo
        return
    if not e['activa'] or len(v) != 2 or entero(v[0], 0, 999) != e['ronda']:
        return
    if nombre == 'MED' and rol in ('A', 'B') and rol not in e['angulos']:
        a = angulo(v[1])
        if a is not None:
            e['angulos'][rol] = a
            if len(e['angulos']) == 2:
                sortear_par(e)
    elif (nombre == 'RES' and rol in ('A', 'B', 'C', 'D')
          and rol not in e['respuestas']):
        b = bit(v[1])
        if b is not None:
            e['respuestas'][rol] = b
            for equipo in EQUIPOS:
                puntuar(e, *equipo)


def sortear_par(e):
    """La fuente del par entrelazado |00> + |11>.

    Cada uno por separado sale 0 o 1 al 50%, mida con el angulo que mida.
    Lo que depende de los angulos es la COINCIDENCIA, y para sortearla hacen
    falta los dos: este es el canal oculto que un par real no necesita.
    """
    dif = (e['angulos']['A'] - e['angulos']['B']) * math.pi / 180
    a = random.getrandbits(1)
    b = a if random.random() < math.cos(dif) ** 2 else 1 - a
    e['medidas'] = (a, b)
    encolar(e, 'OUT', e['ronda'], 'A', a)
    encolar(e, 'OUT', e['ronda'], 'B', b)


def puntuar(e, equipo, rx, ry):
    r = e['respuestas']
    if e['cerrado'].get(equipo) or rx not in r or ry not in r:
        return
    e['cerrado'][equipo] = True
    gana = (e['x'] & e['y']) == (r[rx] ^ r[ry])
    p = e['puntos'][equipo]
    p[0] += 1 if gana else 0
    p[1] += 1
    extra = ''
    if equipo == 'cuantico':
        extra = ' angulos %s %s' % (e['angulos']['A'], e['angulos']['B'])
    print('ronda %d : referee_envia(x=%d,y=%d) -> equipo_%s_responde(%d,%d) -> (%s, eficiencia %d/%d es %d%%%s)' % (
        e['ronda'], e['x'], e['y'], equipo, r[rx], r[ry],
        'gana' if gana else 'pierde', p[0], p[1], 100 * p[0] // p[1], extra))
    # Una tupla por linea: el graficador de Mu la dibuja como dos curvas e
    # ignora el resto. El de Thonny no sirve aca: solo une lineas
    # consecutivas con el mismo texto, y entre dos tuplas va la de la ronda.
    print((porcentaje(e, 'cuantico'), porcentaje(e, 'clasico')))
    print('-' * 80)


def porcentaje(e, equipo):
    g, j = e['puntos'][equipo]
    return 100 * g // j if j else 0


def nueva_ronda(e):
    for equipo, rx, ry in EQUIPOS:
        r = e['respuestas']
        if e['activa'] and not e['cerrado'].get(equipo) and (rx in r or ry in r):
            print('ronda %d %s incompleta: no cuenta' % (e['ronda'], equipo))
    # El numero arranco al azar en nuevo_estado(): si el arbitro se reinicia
    # no repite el de la ultima ronda, que los jugadores ignorarian.
    e['ronda'] = (e['ronda'] + 1) % 1000
    e['x'] = random.getrandbits(1)
    e['y'] = random.getrandbits(1)
    e['activa'] = True
    e['angulos'] = {}
    e['medidas'] = None
    e['respuestas'] = {}
    e['cerrado'] = {}
    e['pendientes'] = []
    # Dos paquetes y no uno con x e y juntos: cada jugador recibe SOLO lo suyo.
    encolar(e, 'IN', e['ronda'], 'X', e['x'])
    encolar(e, 'IN', e['ronda'], 'Y', e['y'])


# -------------------------------------------------------------- las tareas

def leer_entradas(e):
    if config.en_config(pin1):
        return                  # los botones son de atender_config ahora
    a = button_a.was_pressed()  # was_pressed latchea entre sondeos
    b = button_b.was_pressed()
    sacudon = accelerometer.was_gesture('shake')
    if yo['arbitro']:
        if a:
            nueva_ronda(e)
        if b:
            e['cadencia'] = (e['cadencia'] + 1) % len(CADENCIAS)
            e['proxima'] = running_time()
        if sacudon:
            e['puntos'] = {'cuantico': [0, 0], 'clasico': [0, 0]}
            print('puntaje a cero')
    elif e['entrada'] is not None and not e['enviado']:
        if a or b:
            e['eleccion'] = 0 if a else 1   # se puede cambiar hasta sacudir
        if sacudon and e['eleccion'] is not None:
            e['enviado'] = True
            if yo['cuantico']:
                # Medir es mandarle el angulo a la fuente del par, que es
                # el arbitro: la respuesta llega en un OUT.
                encolar(e, 'MED', e['ronda'], angulo_elegido(e))
            else:
                contestar(e, e['eleccion'])


def angulo_elegido(e):
    return ANGULOS[config.get('role')][e['eleccion']]


def emitir(e):
    """Cada pendiente sale REENVIOS veces con el mismo numero de ronda: si
    uno se pierde llega el siguiente, y si llegan todos el receptor lo
    atiende una sola vez. Idempotencia en lugar de acuse de recibo."""
    for p in e['pendientes']:
        radio.send(p[0], *p[1], packed=True)
        p[2] -= 1
    e['pendientes'] = [p for p in e['pendientes'] if p[2] > 0]


def paso_del_arbitro(e):
    cada = CADENCIAS[e['cadencia']]
    if not yo['arbitro'] or cada is None:
        return
    ahora = running_time()
    if ahora >= e['proxima']:
        e['proxima'] = ahora + cada
        nueva_ronda(e)


def atender_config(e):
    """Con el cable de Pin1 a GND, mbml alterna rol y grupo en la pantalla,
    A cambia el rol y B el grupo, y al sacar el cable graba en flash. Bloquea
    mientras tanto: el que configura no esta jugando."""
    if not config.en_config(pin1):
        return
    if config.config_rg(pin1, button_a, button_b):
        aplicar_config()        # con otro rol, el estado viejo no sirve
        e.clear()
        e.update(nuevo_estado())
    e['mostrando'] = None       # mbml uso la pantalla: hay que redibujar


def pantalla_arbitro(e):
    """Dos barras de 10 celdas que crecen de abajo hacia arriba, de a dos:
    columnas 0-1 el equipo cuantico, 3-4 el clasico. Cada celda es 10%, y
    la ultima se enciende en proporcion. El 85% llega a la fila de arriba;
    el 75% no."""
    px = [[0] * 5 for _ in range(5)]
    for base, equipo in ((0, 'cuantico'), (3, 'clasico')):
        g, j = e['puntos'][equipo]
        if not j:
            px[4][base] = px[4][base + 1] = 1   # vacia, pero se ve viva
            continue
        lleno = 10 * g / j
        for k in range(10):
            brillo = 9 if k + 1 <= lleno else int(9 * (lleno - k)) if lleno > k else 0
            px[4 - k // 2][base + k % 2] = brillo
    px[0][2] = (0, 4, 9)[e['cadencia']]         # arriba: la cadencia
    pendiente = e['activa'] and len(e['cerrado']) < len(EQUIPOS)
    px[4][2] = 5 if pendiente else 0            # abajo: ronda abierta
    return ':'.join(''.join(str(b) for b in fila) for fila in px)


def tenue(dibujo, brillo):
    return dibujo.replace('9', str(brillo))


def pantalla_jugador(e):
    if e['entrada'] is None:
        return 'espera'
    if e['salida'] is not None:                 # contestado
        return tenue(DIGITOS[e['salida']], BRILLO_RESPUESTA)
    if e['eleccion'] is None:                   # recien llego el bit
        return DIGITOS[e['entrada']]
    if yo['cuantico']:
        eleccion = DIBUJOS.get(angulo_elegido(e),
                               tenue(DIGITOS[e['eleccion']], BRILLO_ELECCION))
    else:
        eleccion = tenue(DIGITOS[e['eleccion']], BRILLO_ELECCION)
    if e['enviado']:                            # midiendo: espera el OUT
        return tenue(eleccion, BRILLO_RESPUESTA)
    # Eligiendo: el bit y lo elegido se alternan, para no olvidar el bit.
    if running_time() // MS_ALTERNA % 2:
        return eleccion
    return DIGITOS[e['entrada']]


def renderizar(e):
    if yo['arbitro']:
        if e['conflicto']:
            dibujo = 'conflicto'
        else:
            dibujo = pantalla_arbitro(e)
    else:
        dibujo = pantalla_jugador(e)
    if dibujo == e['mostrando']:
        return
    e['mostrando'] = dibujo
    if dibujo == 'conflicto':
        display.show(Image.CONFUSED)
    elif dibujo == 'espera':
        display.show(Image.ASLEEP)
    else:
        display.show(Image(dibujo))


# --------------------------------------------------------------- arranque

def aplicar_config():
    rol = config.get('role')
    if rol not in ROLES:        # quedo una config de otra actividad en flash
        rol = ROLES[0]
        config.set('role', rol)
        config.save()
    (yo['arbitro'], yo['lado'], yo['cuantico']) = CAPACIDADES[rol]
    radio.configure(group=config.get('grupo'), role=rol)


config = mbml.ConfigManager(roles=ROLES, grupos_max=9, grupos_min=1)
config.load()
radio = mbml.Radio(activity=ACTIVITY, channel=0)
aplicar_config()

estado = nuevo_estado()

#           cada (ms)      tarea              ultima vez
tareas = [[MS_RADIO,    bombear_radio,      0],
          [MS_ENTRADAS, leer_entradas,      0],
          [MS_CONFIG,   atender_config,     0],
          [MS_PASO,     paso_del_arbitro,   0],
          [MS_EMISION,  emitir,             0],
          [MS_PANTALLA, renderizar,         0]]

# El planificador cooperativo: cada tarea corre cuando paso su periodo y,
# como ninguna bloquea, todas llegan a horario. Sumar el periodo (en vez de
# reasignar "ahora") evita que el reloj se atrase.
while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora        # venia muy atrasada: resincroniza
            tarea[1](estado)
