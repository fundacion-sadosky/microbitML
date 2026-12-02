"""Pruebas de comportamiento de mbQbell.

    python3 mbQbell/banco/prueba.py            # prueba los fuentes maestros
    python3 mbQbell/banco/prueba.py --flash    # prueba el par minificado

Devuelve 0 si todo pasa y 1 si algo falla, asi que sirve para CI.
"""
import math
import random
import re
import sys

import microbit
import radio
import dispositivos as D

FALLOS = []
COS2 = math.cos(math.pi / 8) ** 2           # 0.8536: el techo cuantico


def ok(cond, msg):
    print(('  OK   ' if cond else '  FALLA') + '  ' + msg)
    if not cond:
        FALLOS.append(msg)


def titulo(t):
    print('\n' + t)


def mesa(cabeza, grupo=1, **ajustes):
    """Los cinco de una mesa: arbitro, equipo cuantico y equipo clasico."""
    return {r: D.crear(cabeza, r + str(grupo), r, grupo, **ajustes)
            for r in 'RABCD'}


def apretar(boton, ns):
    getattr(microbit, 'button_' + boton).apretar(ns['__dev__'])


def inyectar(payload):
    """Un paquete de un intruso: lo reciben todos los buzones."""
    microbit.ACTUAL[0] = 'intruso'
    radio.BUZONES.setdefault('intruso', [])
    radio.send(payload)


def pantalla(ns):
    pix, img = microbit.display.cuadro(ns['__dev__'])
    return getattr(img, 'filas', img)


RENGLON = re.compile(r'ronda -?\d+ : referee_envia\(x=(\d),y=(\d)\) -> '
                     r'equipo_(\w+)_responde\((\d),(\d)\) -> \((gana|pierde), '
                     r'eficiencia \d+/\d+ es \d+%.*\)$')


def renglones(ns, equipo):
    """Las lineas de la consola serie del arbitro para ese equipo, parseadas:
    (x, y, bit1, bit2, gana)."""
    salida = []
    for linea in ns['SERIE']:
        t = RENGLON.match(linea)
        if t and t.group(3) == equipo:
            x, y, _, a, b, res = t.groups()
            salida.append((int(x), int(y), int(a), int(b), res == 'gana'))
    return salida


def sacudir(ns):
    microbit.accelerometer.sacudir(ns['__dev__'])


def jugar(m, roles, estrategia, rondas):
    """El arbitro en manual; cada jugador de roles aprieta A o B segun
    estrategia(rol, bit) -> 0 o 1, y sacude. Devuelve los puntos del
    arbitro."""
    devs = list(m.values())
    for _ in range(rondas):
        apretar('a', m['R'])
        D.correr(devs, 200)
        for rol in roles:
            apretar('ab'[estrategia(rol, m[rol]['estado']['entrada'])], m[rol])
        D.correr(devs, 100)
        for rol in roles:
            sacudir(m[rol])
        D.correr(devs, 400)
    return m['R']['estado']['puntos']


def cuadros(ns, ms):
    """Todo lo que mostro la pantalla de ns durante ms, en pasos de 50."""
    vistos = []
    for _ in range(ms // 50):
        D.correr([ns], 50)
        c = pantalla(ns)
        c = ':'.join(c) if isinstance(c, list) else c
        if c not in vistos:
            vistos.append(c)
    return vistos


def main():
    usar_flash = '--flash' in sys.argv
    cabeza = D.preparar(usar_flash)
    print('mbQbell - banco de pruebas  (%s)'
          % ('par minificado de mbQbell/flash/' if usar_flash
             else 'fuentes maestros'))
    random.seed(11)

    # ---------------------------------------------------------------------
    titulo('1. Una ronda: cada uno recibe SOLO su bit, elige, sacude, puntuan')
    D.reiniciar_bus()
    m = mesa(cabeza)
    R = m['R']
    todos = list(m.values())
    D.correr(todos, 200)
    ok(pantalla(m['C']) == 'ASLEEP', 'sin ronda, el jugador duerme: %r'
       % pantalla(m['C']))
    apretar('a', R)
    D.correr(todos, 300)
    e = R['estado']
    DIG = m['C']['DIGITOS']
    ok(m['A']['estado']['entrada'] == e['x'] == m['C']['estado']['entrada'],
       'Alicia y Carla recibieron x=%d' % e['x'])
    ok(m['B']['estado']['entrada'] == e['y'] == m['D']['estado']['entrada'],
       'Beto y Daniel recibieron y=%d' % e['y'])
    ok(not e['cerrado'] and not e['angulos'],
       'nadie contesta ni mide hasta sacudir')
    ok(pantalla(m['C']) == DIG[e['x']].split(':'),
       'Carla ve su bit brillante')
    apretar('b', m['C'])
    D.correr(todos, 100)
    apretar('a', m['C'])                # se arrepiente: vale la ultima
    vistos = cuadros(m['C'], 1500)
    ok(m['C']['estado']['eleccion'] == 0, 'Carla puede cambiar hasta sacudir')
    ok(DIG[e['x']] in vistos and DIG[0].replace('9', '5') in vistos,
       'eligiendo, se alternan su bit y su eleccion tenue: %r' % vistos)
    for rol in 'ABD':
        bit = m[rol]['estado']['entrada']
        apretar('ab'[bit], m[rol])
    D.correr(todos, 100)
    for rol in 'ABCD':
        sacudir(m[rol])
    D.correr(todos, 400)
    ok(e['cerrado'].get('cuantico') and e['cerrado'].get('clasico'),
       'sacudidos los cuatro, puntuan los dos equipos')
    ok(e['angulos'] == {'A': m['A']['ANGULOS']['A'][e['x']],
                        'B': m['A']['ANGULOS']['B'][e['y']]},
       'el arbitro recibio los angulos elegidos: %r' % e['angulos'])
    ok(m['A']['estado']['salida'] == e['medidas'][0]
       and m['B']['estado']['salida'] == e['medidas'][1],
       'A y B contestaron lo que salio del par: %r' % (e['medidas'],))
    gano = (e['x'] & e['y']) == (0 ^ e['y'])
    ok(e['puntos']['clasico'] == [int(gano), 1],
       'clasico 0 xor %d con x=%d: %r' % (e['y'], e['x'],
                                          e['puntos']['clasico']))
    ok(set(pantalla(m['C'])[0]) <= {'0', '3'},
       'contestado, Carla ve su respuesta tenue: %r' % pantalla(m['C']))
    ok(len(renglones(R, 'clasico')) == 1 and len(renglones(R, 'cuantico')) == 1,
       'la consola serie conto las dos novedades: %r' % R['SERIE'])
    tuplas = [l for l in R['SERIE'] if l.startswith('(') and l.endswith(')')]
    ok(len(tuplas) == 2 and all(len(eval(t)) == 2 for t in tuplas),
       'y una tupla por novedad para el graficador de Mu: %r' % tuplas)

    # ---------------------------------------------------------------------
    titulo('2. La tabla de victorias: x AND y == a XOR b, los 16 casos')
    D.reiniciar_bus()
    R = D.crear(cabeza, 'R1', 'R')
    malos = []
    for x in (0, 1):
        for y in (0, 1):
            for c in (0, 1):
                for d in (0, 1):
                    R['estado'] = R['nuevo_estado']()
                    e = R['estado']
                    e.update(x=x, y=y, respuestas={'C': c, 'D': d})
                    R['puntuar'](e, 'clasico', 'C', 'D')
                    if e['puntos']['clasico'][0] != int((x & y) == (c ^ d)):
                        malos.append((x, y, c, d))
    ok(not malos, 'puntuar coincide con la definicion: %r' % malos)

    # ---------------------------------------------------------------------
    titulo('3. Ninguna estrategia clasica determinista pasa del 75%')
    estrategias = []
    for fc in range(4):
        for fd in range(4):
            # f(bit) codificada en 2 bits: (f(0), f(1))
            estrategias.append(((fc & 1, fc >> 1), (fd & 1, fd >> 1)))
    mejor = 0
    for ec, ed in estrategias:
        g = sum((x & y) == (ec[x] ^ ed[y]) for x in (0, 1) for y in (0, 1))
        mejor = max(mejor, g)
    ok(mejor == 3, 'las 16 estrategias deterministas: la mejor gana %d de 4'
       % mejor)
    D.reiniciar_bus()
    m = {r: D.crear(cabeza, r + '1', r) for r in 'RCD'}
    g, j = jugar(m, 'CD', lambda rol, b: 0, 400)['clasico']
    ok(j == 400, 'el clasico puntuo las 400 rondas: %d' % j)
    ok(abs(g / j - 0.75) < 0.07,
       'la constante (siempre 0) por radio gana %.1f%%' % (100 * g / j))
    ok(all(gana == (not (x & y)) for x, y, _, _, gana
           in renglones(m['R'], 'clasico')),
       'y pierde exactamente cuando x = y = 1')

    # ---------------------------------------------------------------------
    titulo('4. Eligiendo el angulo segun el bit, el cuantico llega a '
           'cos^2(pi/8)')
    D.reiniciar_bus()
    m = {r: D.crear(cabeza, r + '1', r) for r in 'RAB'}
    R = m['R']
    g, j = jugar(m, 'AB', lambda rol, b: b, 1500)['cuantico']
    filas = renglones(R, 'cuantico')
    sigma = math.sqrt(COS2 * (1 - COS2) / j)
    ok(j == 1500, 'puntuo las 1500 rondas: %d' % j)
    ok(abs(g / j - COS2) < 3 * sigma,
       'gana %.1f%% (cos^2(pi/8) = %.1f%%, 3 sigma = %.1f)'
       % (100 * g / j, 100 * COS2, 300 * sigma))
    for x in (0, 1):
        for y in (0, 1):
            caso = [f[4] for f in filas if f[0] == x and f[1] == y]
            s = 3 * math.sqrt(COS2 * (1 - COS2) / len(caso))
            ok(abs(sum(caso) / len(caso) - COS2) < s,
               '(x,y)=(%d,%d): %.1f%% en %d rondas'
               % (x, y, 100 * sum(caso) / len(caso), len(caso)))
    # Sin senalizacion: lo que ve Alicia sola no depende del bit de Beto.
    for y in (0, 1):
        a1 = [f[2] for f in filas if f[1] == y]
        s = 3 * math.sqrt(0.25 / len(a1))
        ok(abs(sum(a1) / len(a1) - 0.5) < s,
           'con y=%d, Alicia saca 1 el %.1f%%: no se entera del bit de Beto'
           % (y, 100 * sum(a1) / len(a1)))

    # ---------------------------------------------------------------------
    titulo('5. El par solo no alcanza: hay que elegir bien el angulo')
    D.reiniciar_bus()
    m = {r: D.crear(cabeza, r + '1', r) for r in 'RAB'}
    g, j = jugar(m, 'AB', lambda rol, b: 0, 800)['cuantico']
    teo = 0.75 * COS2 + 0.25 * (1 - COS2)
    ok(abs(g / j - teo) < 3 * math.sqrt(teo * (1 - teo) / j),
       'siempre boton A, sin mirar el bit: %.1f%% (teorico %.1f%%, peor '
       'que el clasico)' % (100 * g / j, 100 * teo))
    D.reiniciar_bus()
    iguales = {'A': (0.0, 0.0), 'B': (0.0, 0.0)}
    m = {'R': D.crear(cabeza, 'R1', 'R'),
         'A': D.crear(cabeza, 'A1', 'A', ANGULOS=iguales),
         'B': D.crear(cabeza, 'B1', 'B', ANGULOS=iguales)}
    g, j = jugar(m, 'AB', lambda rol, b: b, 800)['cuantico']
    ok(abs(g / j - 0.75) < 0.05, 'ANGULOS todos en 0: gana %.1f%% de %d'
       % (100 * g / j, j))
    ok(all(f[2] == f[3] for f in renglones(m['R'], 'cuantico')),
       'y Alicia y Beto contestan siempre lo mismo')

    # ---------------------------------------------------------------------
    titulo('6. Los dibujos de los angulos')
    D.reiniciar_bus()
    R = D.crear(cabeza, 'R1', 'R')
    A = D.crear(cabeza, 'A1', 'A')
    B = D.crear(cabeza, 'B1', 'B')
    apretar('a', R)
    D.correr([R, A, B], 300)
    for ns, boton, nombre in ((A, 'a', 'MIDE_0'), (A, 'b', 'MIDE_PI_4'),
                              (B, 'a', 'MIDE_PI_8'),
                              (B, 'b', 'MIDE_MENOS_PI_8')):
        apretar(boton, ns)
        vistos = cuadros(ns, 1500)
        ok(ns[nombre] in vistos, '%s, boton %s: se ve %s alternado con su bit'
           % (ns['__dev__'][0], boton.upper(), nombre))
    sacudir(A)
    sacudir(B)
    D.correr([R, A, B], 400)
    ok(R['estado']['angulos'] == {'A': 45.0, 'B': -22.5},
       'mide con el ultimo elegido: %r' % R['estado']['angulos'])

    # ---------------------------------------------------------------------
    titulo('7. Cada rol solo puede lo suyo')
    D.reiniciar_bus()
    R = D.crear(cabeza, 'R1', 'R')
    A = D.crear(cabeza, 'A1', 'A')
    C = D.crear(cabeza, 'C1', 'C')
    trio = [R, A, C]
    sacudir(C)
    apretar('a', A)
    D.correr(trio, 200)
    ok(C['estado']['entrada'] is None and A['estado']['eleccion'] is None,
       'sin ronda, botones y sacudones no hacen nada')
    apretar('a', R)
    D.correr(trio, 300)
    sacudir(C)
    D.correr(trio, 200)
    ok(not C['estado']['enviado'] and 'C' not in R['estado']['respuestas'],
       'sacudir sin elegir no manda nada')
    inyectar('qbell:OUT_GR:1:R:%d,A,1' % R['estado']['ronda'])
    D.correr(trio, 100)
    ok(A['estado']['salida'] is None,
       'Alicia ignora un OUT antes de medir')
    R['estado']['conflicto'] = False    # ese OUT decia venir de R
    apretar('b', A)
    D.correr(trio, 100)
    sacudir(A)
    D.correr(trio, 300)
    ok(A['estado']['enviado'] and R['estado']['angulos'] == {'A': 45.0},
       'Alicia sacude: el arbitro recibe su angulo')
    ok(A['estado']['salida'] is None and 'A' not in R['estado']['respuestas'],
       'sin Beto no hay par: Alicia no tiene que contestar')
    apretar('a', A)
    D.correr(trio, 200)
    ok(A['estado']['eleccion'] == 1, 'despues de medir, el angulo queda firme')
    inyectar('qbell:OUT_GR:1:R:%d,C,1' % R['estado']['ronda'])
    D.correr(trio, 100)
    ok(C['estado']['salida'] is None, 'Carla ignora un OUT: no tiene qubit')
    ok(R['estado']['conflicto'], 'ese OUT decia venir de R: el arbitro '
       'sospecha otro arbitro')
    R['estado']['conflicto'] = False
    inyectar('qbell:IN_GR:1:C:%d,X,1' % ((R['estado']['ronda'] + 5) % 1000))
    D.correr(trio, 100)
    ok(C['estado']['ronda'] == R['estado']['ronda'],
       'un IN que no viene del arbitro no abre ronda')
    ok(not R['estado']['conflicto'],
       'ni hace creer al arbitro que hay otro arbitro')
    inyectar('qbell:MED_GR:1:C:%d,45' % R['estado']['ronda'])
    inyectar('qbell:RES_GR:1:R:%d,1' % R['estado']['ronda'])
    inyectar('qbell:RES_GR:1:Z:%d,1' % R['estado']['ronda'])
    D.correr(trio, 100)
    ok('C' not in R['estado']['angulos'], 'el arbitro no acepta MED de Carla')
    ok(set(R['estado']['respuestas']) == set(),
       'ni RES de roles que no juegan: %r' % R['estado']['respuestas'])
    apretar('a', C)
    D.correr(trio, 100)
    sacudir(C)
    D.correr(trio, 200)
    apretar('b', C)
    D.correr(trio, 100)
    sacudir(C)
    D.correr(trio, 200)
    ok(C['estado']['salida'] == 0 and R['estado']['respuestas'].get('C') == 0,
       'lo sacudido es firme: la primera respuesta de Carla es la que vale')

    # ---------------------------------------------------------------------
    titulo('8. Repetir no suma: cada ronda puntua una vez')
    D.reiniciar_bus()
    m = mesa(cabeza)
    g, j = jugar(m, 'ABCD', lambda rol, b: b, 20)['clasico']
    ok(j == 20 and m['R']['estado']['puntos']['cuantico'][1] == 20, '20 rondas con 3 reenvios por mensaje: %d jugadas' % j)
    ok(m['R']['REENVIOS'] == 3, 'y efectivamente se reenvia 3 veces')

    # ---------------------------------------------------------------------
    titulo('9. Grupos distintos no se pisan')
    D.reiniciar_bus()
    m1 = mesa(cabeza, 1)
    m2 = mesa(cabeza, 2)
    todos = list(m1.values()) + list(m2.values())
    apretar('a', m1['R'])
    D.correr(todos, 400)
    ok(all(m2[r]['estado']['entrada'] is None for r in 'ABCD'),
       'la ronda de la mesa 1 no le llega a la mesa 2')
    ok(not m2['R']['estado']['conflicto'] and not m1['R']['estado']['conflicto'],
       'y los arbitros de mesas distintas no se ven como conflicto')

    # ---------------------------------------------------------------------
    titulo('10. Dos arbitros en un grupo se detectan')
    D.reiniciar_bus()
    R1 = D.crear(cabeza, 'R1', 'R')
    R2 = D.crear(cabeza, 'R2', 'R')
    apretar('a', R1)
    D.correr([R1, R2], 300)
    ok(R2['estado']['conflicto'] and pantalla(R2) == 'CONFUSED',
       'R2 oye la ronda de R1 y muestra CONFUSED')

    # ---------------------------------------------------------------------
    titulo('11. Config heredada de otra actividad')
    D.reiniciar_bus()
    X = D.crear(cabeza, 'X1', 'R')
    X['config'].set('role', 'M')        # un rol de mbSnake
    X['aplicar_config']()
    ok(X['config'].get('role') == 'R' and X['yo']['arbitro'],
       'rol M que no existe vuelve a R: %r' % X['config'].get('role'))

    # ---------------------------------------------------------------------
    titulo('12. Pin1 a GND: rol y grupo ciclando, A y B cambian, graba al '
           'soltar')
    D.reiniciar_bus()
    C = D.crear(cabeza, 'C3', 'C', grupo=3)
    D.correr([C], 200)
    guardados = []
    guardar = C['config'].save
    C['config'].save = lambda: (guardados.append(microbit.CLOCK[0]), guardar())[1]
    t = microbit.CLOCK[0]
    microbit.button_a.apretar('C3', en=t + 40)  # antes del cable: no cuenta
    microbit.pin1.tocar('C3', desde=t + 45, hasta=t + 1000)
    microbit.pin1.tocar('C3', desde=t + 1030, hasta=t + 3000)  # rebote de 30
    microbit.button_a.apretar('C3', en=t + 1500)  # rol C -> D
    microbit.button_b.apretar('C3', en=t + 2200)  # grupo 3 -> 4
    D.correr([C], 3500)
    hist = [(ms - t, v) for ms, v in microbit.display.historial['C3']
            if t < ms <= t + 3000]
    ok([v for ms, v in hist] == ['C', '3', 'D', '4', 'D'],
       'con el cable, rol y grupo se alternan cada %d ms: %r'
       % (hist[1][0] - hist[0][0], hist))
    ok(any(v == 'D' and 1500 <= ms < 1600 for ms, v in hist),
       'A cambia el rol y lo muestra enseguida')
    ok(any(v == '4' and 2200 <= ms < 2300 for ms, v in hist),
       'B cambia el grupo y lo muestra enseguida')
    ok(len(guardados) == 1 and guardados[0] >= t + 3000 + 100,
       'graba UNA vez, al soltar y pasado el rebote: %r'
       % [g - t for g in guardados])
    cfg = open('config.cfg').read()
    ok('role=D' in cfg and 'grupo=4' in cfg,
       'lo grabado: %r' % cfg.replace('\n', ' '))
    ok(C['radio'].group == '4' and C['radio'].role == 'D'
       and not C['yo']['cuantico'],
       'la radio y las capacidades siguen al rol nuevo')
    D.correr([C], 300)
    ok(pantalla(C) == 'ASLEEP', 'al soltar vuelve la actividad: %r'
       % pantalla(C))
    t = microbit.CLOCK[0]
    microbit.pin1.tocar('C3', desde=t + 10, hasta=t + 60)    # un roce
    D.correr([C], 600)
    ok(len(guardados) == 1 and pantalla(C) == 'ASLEEP',
       'un roce del cable sin cambios no graba y devuelve la pantalla')
    microbit.ACTUAL[0] = 'C3'
    microbit.pin1.is_touched()          # otro codigo cambia el modo del pin
    ok(not C['config'].en_config(microbit.pin1),
       'aunque alguien llame is_touched(), en_config() recupera el pull-up')
    C['config'].save = guardar

    # ---------------------------------------------------------------------
    titulo('13. La pantalla del arbitro separa 85% de 75%')
    R = D.crear(cabeza, 'R1', 'R')
    e = R['estado']
    e['puntos'] = {'cuantico': [85, 100], 'clasico': [75, 100]}
    filas = R['pantalla_arbitro'](e).split(':')
    ok(filas[0][0:2] != '00' and filas[0][3:5] == '00',
       'fila de arriba: cuantico encendido, clasico apagado: %r' % filas[0])
    ok(filas[1][3] == '9' and filas[1][4] != '9',
       'el clasico termina a mitad de la fila 2: %r' % filas[1])
    apretar('a', R)
    D.correr([R], 100)
    microbit.accelerometer.sacudir('R1')
    D.correr([R], 100)
    ok(e['puntos'] == {'cuantico': [0, 0], 'clasico': [0, 0]}
       and 'puntaje a cero' in R['SERIE'], 'sacudir pone el puntaje a cero')

    # ---------------------------------------------------------------------
    titulo('14. Una ronda que un equipo deja a medias no cuenta')
    D.reiniciar_bus()
    m = mesa(cabeza)
    apretar('a', m['R'])
    D.correr(list(m.values()), 300)
    apretar('a', m['C'])                # Daniel no contesta
    D.correr(list(m.values()), 100)
    sacudir(m['C'])
    D.correr(list(m.values()), 300)
    apretar('a', m['R'])
    D.correr(list(m.values()), 300)
    ok(m['R']['estado']['puntos']['clasico'][1] == 0,
       'clasico: 0 jugadas')
    ok(any('incompleta' in l for l in m['R']['SERIE']),
       'y la consola serie lo avisa')

    # ---------------------------------------------------------------------
    titulo('15. Basura por radio: nadie se cae')
    D.reiniciar_bus()
    m = mesa(cabeza)
    apretar('a', m['R'])
    D.correr(list(m.values()), 300)
    antes = dict(m['R']['estado']['puntos'])
    ronda = m['R']['estado']['ronda']
    basura = ['qbell', 'qbell:', 'qbell:IN_GR', 'qbell:IN_GR:1:R',
              'qbell:IN_GR:1:R:', 'qbell:IN_GR:1:R:1', 'qbell:IN_GR:1:R:a,X,1',
              'qbell:IN_GR:1:R:5000,X,1', 'qbell:IN_GR:1:R:5,X,7',
              'qbell:IN_GR:1:R:5,X,1,9', 'qbell:IN_GR:1:R:5,Q,1',
              'qbell:OUT_GR:1:R:%d,A,2' % ronda,
              'qbell:MED_GR:1:A:%d,nan' % ronda,
              'qbell:MED_GR:1:A:%d,inf' % ronda,
              'qbell:MED_GR:1:A:%d,1e999' % ronda,
              'qbell:MED_GR:1:A:%d,' % ronda,
              'qbell:RES_GR:1:C:%d,-1' % ronda,
              'qbell:RES_GR:1:C:%d, 1' % ronda,
              'qbell:RES_GR:1:C:x,1', 'qbell:RES_GR:1:C:%d' % ronda,
              'qbell:RES_GR:x:C:%d,1' % ronda, ':::::', ',,,,']
    for i, b in enumerate(basura):
        inyectar(b)
        if i % 5 == 4:
            D.correr(list(m.values()), 40)
    D.correr(list(m.values()), 200)
    ok(m['R']['estado']['puntos'] == antes, '%d paquetes de basura: el '
       'puntaje no cambio' % len(basura))
    ok('C' not in m['R']['estado']['respuestas'],
       'ninguna respuesta falsa de Carla entro')
    ok(m['A']['estado']['ronda'] == ronda, 'ni un IN falso abrio ronda')

    # ---------------------------------------------------------------------
    titulo('16. Corrida larga al azar, perdiendo el 30% de los paquetes')
    D.reiniciar_bus()
    m = mesa(cabeza)
    todos = list(m.values())
    enviar = radio.send

    def con_perdidas(s):
        radio.MAXLEN[0] = max(radio.MAXLEN[0], len(s))
        if random.random() >= 0.3:
            enviar(s)
    radio.send = con_perdidas
    try:
        jugar(m, 'ABCD', lambda rol, b: b, 100)
        cerradas = [len(renglones(m['R'], eq)) for eq in ('cuantico', 'clasico')]
        ok(min(cerradas) > 70,
           'jugando 100 rondas, cerraron %r pese a las perdidas' % cerradas)
        for _ in range(800):
            ns = random.choice(todos)
            accion = random.random()
            if accion < 0.4:
                apretar(random.choice('ab'), ns)
            elif accion < 0.6:
                sacudir(ns)
            D.correr(todos, random.choice((20, 50, 200, 700, 3000)))
    finally:
        radio.send = enviar
    p = m['R']['estado']['puntos']
    ok(all(0 <= g <= j for g, j in p.values()),
       'despues de 800 acciones al azar, puntajes coherentes: %r' % p)
    ok(all(ns['estado']['entrada'] in (None, 0, 1)
           and ns['estado']['eleccion'] in (None, 0, 1) for ns in todos),
       'entradas y elecciones en rango')
    ok(not m['R']['estado']['conflicto'], 'sin conflictos fantasma')

    # ---------------------------------------------------------------------
    titulo('17. Presupuesto de radio')
    ok(radio.MAXLEN[0] <= 64,
       'el payload mas largo fue de %d bytes (limite 64)' % radio.MAXLEN[0])

    print('\n%s' % ('TODO OK' if not FALLOS else
                    '%d FALLAS:\n  ' % len(FALLOS) + '\n  '.join(FALLOS)))
    return 1 if FALLOS else 0


if __name__ == '__main__':
    sys.exit(main())
