from microbit import (display, button_a, button_b, pin1, accelerometer,
                      running_time, Image)
import math
import random
import microbitml as mbml
ACTIVITY = "qbell"
ANGULOS = {'A': (0.0, 45.0),
           'B': (22.5, -22.5)}
MIDE_0 = '90000:90000:90000:90000:90000'
MIDE_PI_8 = '90009:90090:90900:99000:90000'
MIDE_MENOS_PI_8 = '90009:09009:00909:00099:00009'
MIDE_PI_4 = '90000:90000:90000:90000:99999'
DIBUJOS = {0.0: MIDE_0, 22.5: MIDE_PI_8, -22.5: MIDE_MENOS_PI_8,
           45.0: MIDE_PI_4}
CADENCIAS = (None, 8000, 4000)
REENVIOS = 3
MS_ALTERNA = 600
BRILLO_ELECCION = 5
BRILLO_RESPUESTA = 3
MS_RADIO = 20
MS_ENTRADAS = 50
MS_CONFIG = 200
MS_EMISION = 40
MS_PASO = 100
MS_PANTALLA = 100
PROFUNDIDAD_COLA = 10
ROLES = ['R', 'A', 'B', 'C', 'D']
CAPACIDADES = {
    'R':        (True,    '',   False),
    'A':        (False,   'X',  True),
    'B':        (False,   'Y',  True),
    'C':        (False,   'X',  False),
    'D':        (False,   'Y',  False),
}
EQUIPOS = (('cuantico', 'A', 'B'), ('clasico', 'C', 'D'))
DIGITOS = ('09990:90009:90009:90009:09990',
           '00900:09900:00900:00900:09990')
yo = {}
def nuevo_estado():
    return {
        'ronda': random.randrange(1000) if yo.get('arbitro') else -1,
        'pendientes': [],
        'mostrando': None,
        'entrada': None,
        'eleccion': None,
        'enviado': False,
        'salida': None,
        'activa': False,
        'x': 0, 'y': 0,
        'angulos': {},
        'medidas': None,
        'respuestas': {},
        'cerrado': {},
        'puntos': {'cuantico': [0, 0], 'clasico': [0, 0]},
        'cadencia': 0,
        'proxima': 0,
        'conflicto': False,
    }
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
    return v if -360 <= v <= 360 else None
def encolar(e, nombre, *valores):
    e['pendientes'].append([nombre, valores, REENVIOS])
def bombear_radio(e):
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive()
        if not m.valid:
            continue
        if yo['arbitro']:
            atender_arbitro(e, m.name, m.rol, m.valores)
        else:
            atender_jugador(e, m.name, m.rol, m.valores)
def atender_jugador(e, nombre, rol, v):
    if rol != 'R' or len(v) != 3:
        return
    ronda = entero(v[0], 0, 999)
    b = bit(v[2])
    if ronda is None or b is None:
        return
    if nombre == 'IN' and v[1] == yo['lado'] and ronda != e['ronda']:
        e['ronda'] = ronda
        e['entrada'] = b
        e['eleccion'] = None
        e['enviado'] = False
        e['salida'] = None
        e['pendientes'] = []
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
            e['conflicto'] = True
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
    e['ronda'] = (e['ronda'] + 1) % 1000
    e['x'] = random.getrandbits(1)
    e['y'] = random.getrandbits(1)
    e['activa'] = True
    e['angulos'] = {}
    e['medidas'] = None
    e['respuestas'] = {}
    e['cerrado'] = {}
    e['pendientes'] = []
    encolar(e, 'IN', e['ronda'], 'X', e['x'])
    encolar(e, 'IN', e['ronda'], 'Y', e['y'])
def leer_entradas(e):
    if config.en_config(pin1):
        return
    a = button_a.was_pressed()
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
            e['eleccion'] = 0 if a else 1
        if sacudon and e['eleccion'] is not None:
            e['enviado'] = True
            if yo['cuantico']:
                encolar(e, 'MED', e['ronda'], angulo_elegido(e))
            else:
                contestar(e, e['eleccion'])
def angulo_elegido(e):
    return ANGULOS[config.get('role')][e['eleccion']]
def emitir(e):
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
    if not config.en_config(pin1):
        return
    if config.config_rg(pin1, button_a, button_b):
        aplicar_config()
        e.clear()
        e.update(nuevo_estado())
    e['mostrando'] = None
def pantalla_arbitro(e):
    px = [[0] * 5 for _ in range(5)]
    for base, equipo in ((0, 'cuantico'), (3, 'clasico')):
        g, j = e['puntos'][equipo]
        if not j:
            px[4][base] = px[4][base + 1] = 1
            continue
        lleno = 10 * g / j
        for k in range(10):
            brillo = 9 if k + 1 <= lleno else int(9 * (lleno - k)) if lleno > k else 0
            px[4 - k // 2][base + k % 2] = brillo
    px[0][2] = (0, 4, 9)[e['cadencia']]
    pendiente = e['activa'] and len(e['cerrado']) < len(EQUIPOS)
    px[4][2] = 5 if pendiente else 0
    return ':'.join(''.join(str(b) for b in fila) for fila in px)
def tenue(dibujo, brillo):
    return dibujo.replace('9', str(brillo))
def pantalla_jugador(e):
    if e['entrada'] is None:
        return 'espera'
    if e['salida'] is not None:
        return tenue(DIGITOS[e['salida']], BRILLO_RESPUESTA)
    if e['eleccion'] is None:
        return DIGITOS[e['entrada']]
    if yo['cuantico']:
        eleccion = DIBUJOS.get(angulo_elegido(e),
                               tenue(DIGITOS[e['eleccion']], BRILLO_ELECCION))
    else:
        eleccion = tenue(DIGITOS[e['eleccion']], BRILLO_ELECCION)
    if e['enviado']:
        return tenue(eleccion, BRILLO_RESPUESTA)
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
def aplicar_config():
    rol = config.get('role')
    if rol not in ROLES:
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
tareas = [[MS_RADIO,    bombear_radio,      0],
          [MS_ENTRADAS, leer_entradas,      0],
          [MS_CONFIG,   atender_config,     0],
          [MS_PASO,     paso_del_arbitro,   0],
          [MS_EMISION,  emitir,             0],
          [MS_PANTALLA, renderizar,         0]]
while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora
            tarea[1](estado)
