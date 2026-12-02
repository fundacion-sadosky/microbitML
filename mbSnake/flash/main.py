from microbit import (display, button_a, button_b, pin1, accelerometer,
                      running_time, Image)
import random
import microbitml as mbml
ACTIVITY = "snake"
LADO = 5
CELDAS = LADO * LADO
PUNTOS_INICIAL = 3
TOPE_VICTORIA = 6
LARGO_INICIAL = 3
LARGO_MINIMO = 1
ACHIQUE_SACUDIDA = 2
CASTIGO_MORDISCO = 1
HAMBRE_TURNOS = 6
CASTIGO_HAMBRE = 1
TICKS_PUNTAJE = 1
BACKOFF_BASE = 4
BACKOFF_K = 1
CEGUERA_MAX = 1
MS_RADIO = 20
MS_ENTRADAS = 50
MS_CONFIG = 200
MS_TURNO = 750
MS_PANTALLA = 100
PROFUNDIDAD_COLA = 10
REENVIOS = 3
BRILLO_CUERPO = 3
BRILLO_CABEZA = 6
BRILLO_MANZANA = 9
CEGUERA = Image('99999:99999:99999:99999:99999')
RUMBOS = ((0, -1), (1, 0), (0, 1), (-1, 0))
DERECHA = 1
IZQUIERDA = -1
ROLES = ['S', 'D', 'I', 'M']
CAPACIDADES = {
    'S':        (True,      True,       False,        False,       False,   0),
    'D':        (False,     False,      False,        True,        False,   0),
    'I':        (False,     False,      False,        True,        False,   0),
    'M':        (True,      False,      True,         False,       True,    TOPE_VICTORIA),
}
SENTIDO_DEL_ROL = {'D': DERECHA, 'I': IZQUIERDA}
yo = {}
def nuevo_juego():
    medio = LADO // 2
    j = {
        'cola': [(medio, medio + 2), (medio, medio + 1), (medio, medio)],
        'puntos': PUNTOS_INICIAL,
        'largo': LARGO_INICIAL,
        'rumbo': 0,
        'manzana': None,
        'estado': 'J',
        'hambre': 0,
        'inhibido': 0,
        'ceguera': 0,
        'flash': 0,
        'flash_on': False,
        'cuadro': None,
        'conflicto': False,
        'vistos': {},
        'contador': 0,
        'reenvios': 0,
    }
    j['manzana'] = celda_libre(j)
    anotar_cuadro(j)
    return j
def celda_libre(j):
    ocupadas = set(j['cola'])
    libres = [(i % LADO, i // LADO) for i in range(CELDAS)
              if (i % LADO, i // LADO) not in ocupadas]
    if not libres:
        return None
    return random.choice(libres)
def distancia(a, b):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return min(dx, LADO - dx) + min(dy, LADO - dy)
def recortar(j):
    while len(j['cola']) > j['largo']:
        j['cola'].pop(0)
def anotar_cuadro(j):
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
def girar(j, sentido):
    if j['estado'] == 'J':
        j['rumbo'] = (j['rumbo'] + sentido) % len(RUMBOS)
def sumar_puntos(j, delta):
    j['puntos'] += delta
    j['flash'] = TICKS_PUNTAJE
    if j['puntos'] <= 0:
        j['puntos'] = 0
        j['estado'] = 'M'
    elif yo['tope'] and j['puntos'] >= yo['tope']:
        j['estado'] = 'V'
def achicar_cola(j, cuanto):
    j['largo'] -= cuanto
    if j['largo'] < LARGO_MINIMO:
        j['largo'] = LARGO_MINIMO
    recortar(j)
def mover_manzana(j):
    if j['estado'] != 'J' or j['inhibido'] > 0:
        return
    costo = BACKOFF_BASE + BACKOFF_K * distancia(j['manzana'], j['cola'][-1])
    destino = celda_libre(j)
    if destino is None:
        return
    j['manzana'] = destino
    achicar_cola(j, ACHIQUE_SACUDIDA)
    j['inhibido'] = costo
    j['ceguera'] = min(costo, CEGUERA_MAX) if CEGUERA_MAX else costo
def avanzar(j):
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
    cabeza = ((x + dx) % LADO, (y + dy) % LADO)
    j['cola'].append(cabeza)
    recortar(j)
    cuerpo = j['cola'][:-1]
    comio = cabeza == j['manzana']
    if comio:
        j['largo'] += 1
        j['hambre'] = 0
        sumar_puntos(j, +1)
        if j['largo'] >= CELDAS:
            j['estado'] = 'V'
        if j['estado'] == 'J':
            j['manzana'] = celda_libre(j)
            if j['manzana'] is None:
                j['estado'] = 'V'
    elif cabeza in cuerpo:
        sumar_puntos(j, -CASTIGO_MORDISCO)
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
def bombear_radio(j):
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive()
        if not m.valid:
            continue
        if m.name == 'EST':
            if yo['autoridad']:
                j['conflicto'] = True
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
        return
    a = button_a.was_pressed()
    b = button_b.was_pressed()
    if j['cuadro'] and j['cuadro'][3] != 'J':
        if a or b:
            if yo['autoridad']:
                reiniciar(j)
            else:
                radio.send("REI")
        return
    if yo['gira_local']:
        if a:
            girar(j, IZQUIERDA)
        if b:
            girar(j, DERECHA)
    if yo['envia_giros'] and (a or b):
        j['contador'] = (j['contador'] + 1) % 100
        j['reenvios'] = REENVIOS
    if j['reenvios'] > 0:
        j['reenvios'] -= 1
        radio.send("GIR", j['contador'])
    if yo['manzana'] and accelerometer.was_gesture('shake'):
        mover_manzana(j)
def atender_config(j):
    if config.config_rg(pin1, button_a, button_b, mostrar_config):
        aplicar_config()
        j['conflicto'] = False
def paso_del_juego(j):
    if not yo['autoridad']:
        return
    avanzar(j)
    anotar_cuadro(j)
    bits, cabeza, manzana, estado, puntos, flash = j['cuadro']
    radio.send("EST", '{:07x}'.format(bits), cabeza, manzana, estado,
               puntos, flash, packed=True)
def renderizar(j):
    if j['conflicto']:
        display.show(Image.CONFUSED)
        return
    if yo['manzana'] and j['ceguera'] > 0:
        display.show(CEGUERA)
        return
    if j['cuadro'] is None:
        display.show(Image.ASLEEP)
        return
    bits, cabeza, manzana, estado, puntos, flash = j['cuadro']
    if estado == 'V':
        display.show(Image.HAPPY)
        return
    if estado == 'M':
        display.show(Image.SKULL)
        return
    if flash > 0:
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
def mostrar_config():
    display.show(str(config.get('role')) + str(config.get('grupo')))
def aplicar_config():
    rol = config.get('role')
    if rol not in ROLES:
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
    juego['cuadro'] = None
tareas = [[MS_RADIO,    bombear_radio,   0],
          [MS_ENTRADAS, leer_entradas,   0],
          [MS_CONFIG,   atender_config,  0],
          [MS_TURNO,    paso_del_juego,  0],
          [MS_PANTALLA, renderizar,      0]]
while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora
            tarea[1](juego)
