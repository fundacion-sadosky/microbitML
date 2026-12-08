#
# mbTele - una tele de tubo repartida en el aula
#
# v261128 - primera version, sobre microbitml
#
# Roles:
#   E -> Emisor: la emisora. Elige que sale al aire con los botones
#        (A, B, A+B) y lo difunde a todo su grupo.
#   R -> Receptor: la tele. Sin senal muestra estatica; cuando recibe algo
#        valido lo muestra 10 segundos y despues vuelve a la estatica.
#
# El GRUPO es el canal de television: varias emisoras pueden convivir en el
# aula y cada tele sintoniza la suya con los botones (Pin1 a GND + B).
#
# Topologia: difusion en un solo sentido. La emisora es la autoridad de lo
# que se ve; las teles son espejos con un estado propio de respaldo. No hay
# intenciones de vuelta, y por eso no hace falta el contador de idempotencia
# que usa mbSnake: mostrar dos veces la misma imagen es inocuo, asi que
# repetir el envio es suficiente contra la perdida de paquetes.
#
# OJO al editar: el editor web guarda el fuente tal cual en el micro:bit, y
# hay ~30 KB para main.py mas microbitml.py. Los comentarios ocupan lugar.
#
# Licencia: [GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)
# (C) [Robotica - AITEC - CNBA](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica)
# (C) 2026 - [Fundacion Sadosky](https://fundacionsadosky.org.ar/)
#

from microbit import (display, button_a, button_b, pin1, running_time, Image)
import microbitml as mbml

ACTIVITY = "tele"           # 4 caracteres: mbml trunca activity[:5]

LADO = 5                    # la matriz de LEDs es de 5x5
DIGITOS = '0123456789'      # los brillos validos en una cadena de Image()

MS_PERSISTENCIA = 10000     # cuanto dura en pantalla lo que se recibe
MS_ANTIRREBOTE = 250        # tras emitir, ignora los botones un rato

# --- cadencias del planificador, en milisegundos -------------------------
MS_RADIO = 20               # drenar la cola de la radio
MS_ENTRADAS = 50            # botones
MS_CONFIG = 200             # pin1 + A/B para cambiar rol y grupo
MS_PANTALLA = 120           # redibujar, y el cuadro de la estatica

PROFUNDIDAD_COLA = 10       # igual al queue= que configura mbml
REENVIOS = 3                # veces que se repite cada emision

# --- lo que sale al aire --------------------------------------------------
#
# Se guardan como CADENA porque es la cadena lo que viaja por radio. La
# emisora construye su propia Image() para verse a si misma.
AL_AIRE = {
    'A':  '09090:09090:00000:90009:09990',      # una cara
    'B':  '09090:99999:99999:09990:00900',      # un corazon
    'AB': '00900:09990:99999:09990:00900',      # un rombo
}

# --- la estatica ----------------------------------------------------------
#
# Cuadros PREHECHOS, construidos una sola vez al arrancar. Sortear pixeles
# con random() en cada cuadro gastaria CPU para siempre y se nota en un
# dispositivo que ademas tiene que atender la radio.
ESTATICA = (
    Image('30900:09030:90009:03090:00903'),
    Image('09030:90300:03009:90030:30900'),
    Image('90003:03090:30900:00309:09030'),
    Image('00930:30009:09300:90090:03009'),
    Image('03090:00903:30090:09003:90300'),
    Image('90090:30903:00030:93009:00390'),
)

# La emisora antes de poner algo al aire: un punto, como el testigo de un
# equipo encendido.
STANDBY = Image('00000:00000:00900:00000:00000')

# --- roles ----------------------------------------------------------------
# R va primero porque es el que queda despues de flashear, y una tele sola
# mostrando estatica ya es algo: se entiende que falta la senal.
ROLES = ['R', 'E']

#                emite  muestra_recibido
CAPACIDADES = {
    'R':        (False, True),
    'E':        (True,  False),
}

yo = {}


# ------------------------------------------------------------- el estado

def nuevo_estado():
    return {
        'imagen': None,         # la Image() que hay que mostrar, si hay
        'vence': 0,             # cuando deja de mostrarse
        'cuadro': 0,            # indice del cuadro de estatica
        'mostrando': None,      # lo ultimo que se mando a la pantalla
        'pendiente': None,      # cadena por emitir
        'reenvios': 0,          # cuantas veces falta repetirla
        'mudo_hasta': 0,        # antirrebote de los botones
        'conflicto': False,     # otra emisora en el mismo canal
    }


def sanitizar(valores):
    """Lo que llega por radio no se le pasa a Image() sin mirarlo.

    Una cadena malformada levanta ValueError, y una excepcion sin atender
    en un micro:bit deja el equipo muerto con una cara triste: la tele se
    apaga porque alguien emitio basura. Asi que se valida la forma exacta,
    5 filas de 5 digitos, y despues igual se construye bajo try/except.
    """
    if len(valores) != LADO:
        return None
    for fila in valores:
        if len(fila) != LADO:
            return None
        for c in fila:
            if c not in DIGITOS:
                return None
    try:
        return Image(':'.join(valores))
    except Exception:
        return None


# -------------------------------------------------------------- las tareas

def bombear_radio(e):
    """Drena la cola de la radio.

    Acotado a la profundidad de la cola, y no "hasta que no venga nada":
    mbml devuelve lo mismo con la cola vacia que con un paquete de otro
    grupo, y cortar al primer descarte dejaria los nuestros adentro.
    """
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive('IMG')
        if not m.valid:
            continue                # continue, NO break
        if m.rol != 'E':            # solo la emisora emite
            continue
        if yo['emite']:
            e['conflicto'] = True   # otra emisora en mi canal
            continue
        if not yo['muestra_recibido']:
            continue
        imagen = sanitizar(m.valores)
        if imagen is None:
            continue                # basura: la tele sigue con su estatica
        e['imagen'] = imagen
        e['vence'] = running_time() + MS_PERSISTENCIA


def leer_entradas(e):
    if pin1.is_touched():
        return                      # los botones son de atender_config ahora

    # Se consultan los dos estados ANTES de los latches, porque A+B solo se
    # reconoce mirando si estan apretados a la vez.
    ambos = button_a.is_pressed() and button_b.is_pressed()
    a = button_a.was_pressed()
    b = button_b.was_pressed()

    if yo['emite'] and running_time() >= e['mudo_hasta']:
        cual = None
        if ambos or (a and b):
            cual = 'AB'
        elif a:
            cual = 'A'
        elif b:
            cual = 'B'
        if cual:
            e['pendiente'] = AL_AIRE[cual]
            e['reenvios'] = REENVIOS
            e['imagen'] = Image(e['pendiente'])    # verse a si misma
            e['vence'] = 0                         # la emisora no caduca
            e['mudo_hasta'] = running_time() + MS_ANTIRREBOTE

    if e['reenvios'] > 0 and e['pendiente']:
        # El ':' de Image() es el mismo separador de campos que usa mbml, asi
        # que viaja con comas y packed=True: del otro lado mbml devuelve las
        # cinco filas ya separadas en valores.
        e['reenvios'] -= 1
        radio.send("IMG", e['pendiente'].replace(':', ','), packed=True)


def atender_config(e):
    if config.config_rg(pin1, button_a, button_b, mostrar_config):
        aplicar_config()            # config_rg ya guardo en flash
        e['conflicto'] = False      # con el rol nuevo puede no haber conflicto
        e['imagen'] = None          # al cambiar de canal, se pierde la senal
        e['vence'] = 0


def renderizar(e):
    # Tocar el logo muestra rol y grupo alternados: sirve para repartir los
    # equipos sin entrar al modo configuracion. Lo resuelve mbml; aca solo
    # hay que cederle la pantalla.
    if config.mostrar_rg():
        e['mostrando'] = None       # al soltar el logo, redibujar
        return
    if e['conflicto']:
        mostrar(e, Image.CONFUSED)  # dos emisoras en el mismo canal
        return

    if e['imagen'] is not None:
        if e['vence'] == 0 or running_time() < e['vence']:
            mostrar(e, e['imagen'])
            return
        e['imagen'] = None          # se termino la emision

    if yo['emite']:
        mostrar(e, STANDBY)
        return

    e['cuadro'] = (e['cuadro'] + 1) % len(ESTATICA)
    mostrar(e, ESTATICA[e['cuadro']])


def mostrar(e, imagen):
    """Manda a la pantalla solo si cambio.

    display.show() con una sola Image() no bloquea, pero reescribir 25
    pixeles diez veces por segundo para dejarlos iguales es trabajo que se
    le saca a la radio.
    """
    if e['mostrando'] is not imagen:
        display.show(imagen)
        e['mostrando'] = imagen


# --------------------------------------------------------------- arranque

def mostrar_config():
    # Dos caracteres: show() les pone 400 ms a cada uno. Es el unico lugar
    # donde bloquear esta bien: config_rg ya bloquea, y el que configura no
    # esta mirando la tele.
    display.show(str(config.get('role')) + str(config.get('grupo')))


def aplicar_config():
    """Se vuelve a llamar cada vez que cambia el rol, en caliente."""
    rol = config.get('role')
    if rol not in ROLES:            # quedo una config de otra actividad
        rol = ROLES[0]
        config.set('role', rol)
        config.save()
    (yo['emite'], yo['muestra_recibido']) = CAPACIDADES[rol]
    radio.configure(group=config.get('grupo'), role=rol)


config = mbml.ConfigManager(roles=ROLES, grupos_max=9, grupos_min=1)
config.load()
radio = mbml.Radio(activity=ACTIVITY, channel=0)
aplicar_config()

estado = nuevo_estado()

#           cada (ms)      tarea            ultima vez
tareas = [[MS_RADIO,    bombear_radio,   0],
          [MS_ENTRADAS, leer_entradas,   0],
          [MS_CONFIG,   atender_config,  0],
          [MS_PANTALLA, renderizar,      0]]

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
