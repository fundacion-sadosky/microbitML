#
# mbNombreActividad - una linea de que hace
# (C) autoria, licencia
#
# Roles: ... (una linea por rol, que se entienda sin leer el codigo)
#
# OJO al editar: el editor web guarda el fuente tal cual en el micro:bit, y
# hay ~30 KB para main.py mas microbitml.py. Los comentarios ocupan lugar: si
# la explicacion crece, va a notas-de-diseno.md.
#

from microbit import (display, button_a, button_b, pin1, accelerometer,
                      running_time, Image)
import random
import microbitml as mbml

ACTIVITY = "xxxxx"          # 5 caracteres o menos: mbml trunca activity[:5]

# --- constantes de la dinamica -------------------------------------------
# TODO: las de tu actividad. Con nombre, no numeros sueltos en el codigo:
# el docente va a querer ajustarlas en el aula sin leer las funciones.

# --- cadencias del planificador, en milisegundos -------------------------
MS_RADIO = 20               # drenar la cola de la radio
MS_ENTRADAS = 50            # botones y acelerometro
MS_CONFIG = 200             # pin1 + A/B para cambiar rol y grupo
MS_PASO = 750               # un paso de la actividad
MS_PANTALLA = 100           # redibujar

PROFUNDIDAD_COLA = 10       # igual al queue= que configura mbml

# --- roles ----------------------------------------------------------------
# El PRIMERO es el que queda despues de flashear, porque ConfigManager
# arranca en roles[0] y cargar firmware borra la configuracion. Poné primero
# el que deje al dispositivo haciendo algo util solo, si existe.
ROLES = ['A', 'B']

# La asimetria entre roles vive en esta tabla y no desparramada por el
# programa: asi se lee de un vistazo quien puede que, y agregar un rol es
# agregar una fila.
#                puede_X  puede_Y  escucha_Z
CAPACIDADES = {
    'A':        (True,    False,   True),
    'B':        (False,   True,    False),
}

# Lo que ESTE dispositivo puede hacer. Lo llena aplicar_config() y se puede
# volver a llamar en caliente cuando cambia el rol.
yo = {}


# ------------------------------------------------------------- el estado
#
# Todo el estado vive en UN diccionario que las funciones reciben como
# parametro. Asi ninguna funcion declara "global": mutar las claves de un
# diccionario no es reasignar su nombre, y esa diferencia es material
# didactico de la actividad misma.

def nuevo_estado():
    return {
        # TODO: el estado de tu actividad
        'mostrando': None,       # lo ultimo que se mando a la pantalla
        'vistos': {},            # ultimo contador atendido, por rol
        'contador': 0,           # numero de las intenciones que mando yo
        'reenvios': 0,           # cuantas veces falta repetir la ultima
        'conflicto': False,      # dos autoridades en el mismo grupo
    }


# -------------------------------------------------------------- las tareas

def bombear_radio(e):
    """Drena la cola de la radio.

    Acotado a la profundidad de la cola, y no "hasta que no venga nada":
    mbml devuelve lo mismo con la cola vacia que con un paquete de otro
    grupo, y cortar al primer descarte dejaria los nuestros adentro.
    """
    for _ in range(PROFUNDIDAD_COLA):
        m = radio.receive()
        if not m.valid:
            continue            # continue, NO break
        # OJO: m es el MISMO objeto en cada vuelta. Copia lo que necesites.

        # TODO: atender por m.name, y verificar que el emisor tenga derecho
        # a mandar eso: m.rol dice quien fue.
        #
        # Y VALIDAR: m.valores son cadenas, pueden venir menos de las que
        # esperas, y cualquiera puede emitir en tu grupo. Una excepcion sin
        # atender deja el equipo muerto con una cara triste hasta que lo
        # reinicien. Validar la forma exacta y envolver en try/except.
        pass


def leer_entradas(e):
    if config.en_config(pin1):
        return                  # los botones son de atender_config ahora

    a = button_a.was_pressed()  # was_pressed latchea entre sondeos
    b = button_b.was_pressed()

    # TODO: que hace cada rol con los botones, segun yo[...]

    if e['reenvios'] > 0:
        # Mismo numero en los tres envios: si uno se pierde llega el
        # siguiente, y si llegan los tres se aplica una sola vez.
        # Idempotencia en lugar de acuse de recibo.
        e['reenvios'] -= 1
        radio.send("INT", e['contador'])


def atender_config(e):
    """Con el cable de Pin1 a GND, mbml alterna rol y grupo en la pantalla,
    A cambia el rol y B el grupo, y al sacar el cable graba en flash. Nunca
    leas pin1 directamente: is_touched() le saca el pull-up."""
    if not config.en_config(pin1):
        return
    if config.config_rg(pin1, button_a, button_b):
        aplicar_config()        # config_rg ya guardo en flash
        e['conflicto'] = False  # con el rol nuevo puede no haber conflicto
    e['mostrando'] = None       # mbml uso la pantalla: hay que redibujar


def paso_de_la_actividad(e):
    # TODO: el avance de la actividad. Si hay autoridad, arrancar con:
    #     if not yo['autoridad']:
    #         return
    # y terminar emitiendo el estado por radio.
    pass


def renderizar(e):
    if e['conflicto']:
        display.show(Image.CONFUSED)    # dos autoridades: a reconfigurar
        return
    # TODO: dibujar. Nada que bloquee: display.show(Image) y set_pixel estan
    # bien; scroll y show de cadenas de mas de un caracter, no.


# --------------------------------------------------------------- arranque

def aplicar_config():
    """Se vuelve a llamar cada vez que cambia el rol, en caliente."""
    rol = config.get('role')
    if rol not in ROLES:        # quedo una config de otra actividad en flash
        rol = ROLES[0]
        config.set('role', rol)
        config.save()
    (yo['puede_X'], yo['puede_Y'], yo['escucha_Z']) = CAPACIDADES[rol]
    radio.configure(group=config.get('grupo'), role=rol)


config = mbml.ConfigManager(roles=ROLES, grupos_max=9, grupos_min=1)
config.load()
radio = mbml.Radio(activity=ACTIVITY, channel=0)
aplicar_config()

estado = nuevo_estado()

#           cada (ms)      tarea                  ultima vez
tareas = [[MS_RADIO,    bombear_radio,          0],
          [MS_ENTRADAS, leer_entradas,          0],
          [MS_CONFIG,   atender_config,         0],
          [MS_PASO,     paso_de_la_actividad,   0],
          [MS_PANTALLA, renderizar,             0]]

# El planificador cooperativo: cada tarea corre cuando paso su periodo y,
# como ninguna bloquea, todas llegan a horario. Sumar el periodo (en vez de
# reasignar "ahora") evita que el reloj de la actividad se atrase.
#
# No hay interrupciones a nivel Python en este port, asi que esto es la
# unica forma de hacer varias cosas a la vez... y tambien el motivo de que
# no haya nada que sincronizar: ninguna tarea puede interrumpir a otra.
while True:
    ahora = running_time()
    for tarea in tareas:
        if ahora - tarea[2] >= tarea[0]:
            tarea[2] += tarea[0]
            if ahora - tarea[2] >= tarea[0]:
                tarea[2] = ahora        # venia muy atrasada: resincroniza
            tarea[1](estado)
