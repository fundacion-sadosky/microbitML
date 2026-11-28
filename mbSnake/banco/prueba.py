"""Pruebas de comportamiento de mbSnake.

    python3 mbSnake/banco/prueba.py            # prueba los fuentes maestros
    python3 mbSnake/banco/prueba.py --flash    # prueba el par minificado

Devuelve 0 si todo pasa y 1 si algo falla, asi que sirve para CI.
"""
import random
import sys

import microbit
import radio
import dispositivos as D

FALLOS = []


def ok(cond, msg):
    print(('  OK   ' if cond else '  FALLA') + '  ' + msg)
    if not cond:
        FALLOS.append(msg)


def titulo(t):
    print('\n' + t)


def render_tablero(ns, dev):
    """Dibuja el tablero de ese dispositivo con el destello del puntaje
    apagado. Sin esto la prueba depende de si justo cambio el puntaje."""
    cuadro = ns['juego']['cuadro']
    ns['juego']['cuadro'] = cuadro[:5] + (0,)
    ns['juego']['flash_on'] = False
    microbit.ACTUAL[0] = dev
    ns['renderizar'](ns['juego'])
    return microbit.display.cuadro(dev)


def main():
    usar_flash = '--flash' in sys.argv
    cabeza = D.preparar(usar_flash)
    print('mbSnake - banco de pruebas  (%s)'
          % ('par minificado de mbSnake/flash/' if usar_flash
             else 'fuentes maestros'))
    random.seed(7)

    # ---------------------------------------------------------------------
    titulo('1. La pared envuelve, y a largo 6 en linea recta se muerde')
    D.reiniciar_bus()
    S = D.crear(cabeza, 'S1', 'S')
    j = S['juego']
    j['cola'] = [(2, 2)]
    j['largo'] = 1
    j['rumbo'] = 1                      # derecha
    j['manzana'] = (0, 0)
    for _ in range(7):
        S['avanzar'](j)
    ok(j['cola'][-1] == (4, 2),
       'tras 7 pasos a la derecha desde x=2 quedo en x=%d (envolvio)'
       % j['cola'][-1][0])

    for largo, espera_mordisco in ((5, False), (6, True)):
        j = S['nuevo_juego']()
        j['cola'] = [((2 - k) % 5, 2) for k in range(largo)][::-1]
        j['largo'] = largo
        j['rumbo'] = 1
        j['manzana'] = (0, 4)           # lejos: no come en el camino
        antes = j['puntos']
        for _ in range(5):
            S['avanzar'](j)
        mordio = j['puntos'] < antes
        ok(mordio == espera_mordisco,
           'largo %d en linea recta: %s'
           % (largo, 'se muerde' if mordio else 'sobrevive'))

    # ---------------------------------------------------------------------
    titulo('2. D e I piden giro por radio; la autoridad lo aplica UNA vez')
    D.reiniciar_bus()
    M = D.crear(cabeza, 'M1', 'M')
    Dd = D.crear(cabeza, 'D1', 'D')
    I = D.crear(cabeza, 'I1', 'I')
    devs = [M, Dd, I]
    D.correr(devs, 800)
    r0 = M['juego']['rumbo']
    microbit.button_a.apretar('D1')
    D.correr(devs, 300)
    ok(M['juego']['rumbo'] == (r0 + 1) % 4,
       'un toque en D giro a la derecha: rumbo %d -> %d'
       % (r0, M['juego']['rumbo']))
    r1 = M['juego']['rumbo']
    D.correr(devs, 600)
    ok(M['juego']['rumbo'] == r1,
       'los %d reenvios NO volvieron a girar (idempotencia)' % M['REENVIOS'])
    microbit.button_a.apretar('I1')
    D.correr(devs, 300)
    ok(M['juego']['rumbo'] == (r1 - 1) % 4, 'un toque en I giro a la izquierda')

    titulo('3. Cada rol solo puede lo suyo')
    rm = M['juego']['rumbo']
    microbit.button_a.apretar('M1')
    microbit.button_b.apretar('M1')
    D.correr(devs, 300)
    ok(M['juego']['rumbo'] == rm, 'los botones de M no giran la vibora')
    mz = M['juego']['manzana']
    microbit.accelerometer.sacudir('D1')
    microbit.accelerometer.sacudir('I1')
    D.correr(devs, 300)
    ok(M['juego']['manzana'] == mz, 'sacudir D o I no mueve la manzana')

    # ---------------------------------------------------------------------
    titulo('4. Las tres pantallas muestran lo mismo')
    D.correr(devs, 2000)
    cuadros = [ns['juego']['cuadro'] for ns in devs]
    ok(cuadros[0] == cuadros[1] == cuadros[2],
       'cuadro identico en M, D e I: %r' % (cuadros[0],))
    pm, _ = render_tablero(M, 'M1')
    pd, _ = render_tablero(Dd, 'D1')
    pi, _ = render_tablero(I, 'I1')
    ok(pm == pd == pi and len(pm) >= 2,
       'pixeles dibujados identicos (%d encendidos)' % len(pm))

    # ---------------------------------------------------------------------
    titulo('5. El sacudon acorta la vibora pero NO le toca el puntaje')
    j = M['juego']
    j['estado'] = 'J'
    j['largo'] = 5
    j['inhibido'] = 0
    j['ceguera'] = 0
    j['puntos'] = 3
    j['cola'] = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
    j['manzana'] = (4, 3)
    dist = M['distancia'](j['manzana'], j['cola'][-1])
    microbit.accelerometer.sacudir('M1')
    microbit.ACTUAL[0] = 'M1'
    M['leer_entradas'](j)
    ok(j['largo'] == 3, 'la vibora paso de 5 a %d secciones' % j['largo'])
    ok(j['puntos'] == 3,
       'el puntaje quedo en %d: el sacudon NO resta puntos' % j['puntos'])
    ok(len(j['cola']) == 3, 'la cola se recorto de verdad (%d celdas)' % len(j['cola']))
    ok(j['estado'] == 'J', 'y la partida sigue: el sacudon nunca gana')
    ok(j['inhibido'] == M['BACKOFF_BASE'] + M['BACKOFF_K'] * dist,
       'inhibicion = BASE + K*%d = %d turnos' % (dist, j['inhibido']))
    ok(0 < j['ceguera'] <= M['CEGUERA_MAX'] and j['ceguera'] <= j['inhibido'],
       'la ceguera (%d) esta acotada por CEGUERA_MAX y por la inhibicion (%d)'
       % (j['ceguera'], j['inhibido']))
    mz2 = j['manzana']
    microbit.accelerometer.sacudir('M1')
    M['leer_entradas'](j)
    ok(j['manzana'] == mz2 and j['largo'] == 3,
       'el segundo sacudon fue ignorado porque estaba inhibido')
    M['renderizar'](j)
    _, img = microbit.display.cuadro('M1')
    ok(img is M['CEGUERA'], 'M ve la pantalla cegada mientras se recarga')
    pd2, imgd = render_tablero(Dd, 'D1')
    ok(imgd is None and len(pd2) >= 2,
       'D no se ciega: sigue viendo el tablero (%d pixeles)' % len(pd2))
    dmax = max(M['distancia']((x, y), (0, 0)) for x in range(5) for y in range(5))
    ok(dmax == 4, 'distancia maxima en el toro = %d, no 8' % dmax)

    # ---------------------------------------------------------------------
    titulo('6. El puntaje sube comiendo y baja por mordisco o por hambre')
    j = M['juego']
    for k, v in (('estado', 'J'), ('puntos', 3), ('largo', 3), ('inhibido', 0),
                 ('ceguera', 0), ('flash', 0), ('hambre', 0), ('rumbo', 1)):
        j[k] = v
    j['cola'] = [(0, 2), (1, 2), (2, 2)]
    j['manzana'] = (3, 2)
    M['avanzar'](j)
    ok(j['puntos'] == 4 and j['largo'] == 4,
       'comer: +1 punto y +1 seccion (puntos %d, largo %d)'
       % (j['puntos'], j['largo']))
    ok(j['hambre'] == 0, 'y comer reseteo el reloj del hambre')

    j['estado'] = 'J'
    j['puntos'] = 3
    j['flash'] = 0
    j['cola'] = [((2 - k) % 5, 2) for k in range(6)][::-1]
    j['largo'] = 6
    j['rumbo'] = 1
    j['manzana'] = (0, 4)
    largo_antes = j['largo']
    for _ in range(5):
        M['avanzar'](j)
        if j['puntos'] < 3:
            break
    ok(j['puntos'] == 2, 'morderse resto un punto: quedo en %d' % j['puntos'])
    ok(j['largo'] == largo_antes,
       'y NO la acorto: sigue en %d secciones (estan desacoplados)' % j['largo'])

    titulo('6b. El hambre es la via de victoria del jugador manzana')
    j = M['juego']
    for k, v in (('estado', 'J'), ('puntos', 5), ('largo', 1), ('inhibido', 0),
                 ('ceguera', 0), ('flash', 0), ('hambre', 0), ('rumbo', 1)):
        j[k] = v
    j['cola'] = [(0, 0)]
    j['manzana'] = (2, 4)               # lejos: no la va a comer de casualidad
    for turno in range(M['HAMBRE_TURNOS']):
        antes = j['puntos']
        M['avanzar'](j)
        if j['puntos'] < antes and j['hambre'] == 0:
            break
    ok(j['puntos'] == 4 and turno + 1 == M['HAMBRE_TURNOS'],
       'a los %d turnos sin comer perdio un punto (quedo en %d)'
       % (turno + 1, j['puntos']))
    hambre_antes = j['hambre']
    microbit.ACTUAL[0] = 'M1'
    j['inhibido'] = 0
    microbit.accelerometer.sacudir('M1')
    M['leer_entradas'](j)
    ok(j['hambre'] == hambre_antes,
       'sacudir NO resetea el hambre: sigue en %d' % j['hambre'])

    titulo('6c. Los finales y el puntaje viajan por radio')
    j = M['juego']
    j['estado'] = 'J'
    j['puntos'] = 1
    j['flash'] = 0
    j['cola'] = [((2 - k) % 5, 2) for k in range(6)][::-1]
    j['largo'] = 6
    j['rumbo'] = 1
    j['manzana'] = (0, 4)
    for _ in range(10):
        M['avanzar'](j)
        if j['estado'] != 'J':
            break
    ok(j['estado'] == 'M',
       'de 1 punto a 0 por mordisco: gana la manzana (estado %r)' % j['estado'])
    D.correr(devs, 1600)
    ok(Dd['juego']['cuadro'][3] == 'M', 'D recibio el final por radio')
    _, imgd = microbit.display.cuadro('D1')
    ok(imgd == 'SKULL', 'y muestra la calavera')
    microbit.button_a.apretar('D1')
    D.correr(devs, 1600)
    ok(M['juego']['estado'] == 'J'
       and M['juego']['puntos'] == M['PUNTOS_INICIAL'],
       'D pidio revancha: la autoridad reinicio con %d puntos'
       % M['juego']['puntos'])

    j = M['juego']
    j['puntos'] = M['TOPE_VICTORIA'] - 1
    j['largo'] = 3
    j['flash'] = 0
    j['hambre'] = 0
    j['cola'] = [(0, 2), (1, 2), (2, 2)]
    j['rumbo'] = 1
    j['manzana'] = (3, 2)
    M['avanzar'](j)
    ok(j['estado'] == 'V' and j['puntos'] == M['TOPE_VICTORIA'],
       'llegar a %d puntos gana la vibora, con largo %d'
       % (M['TOPE_VICTORIA'], j['largo']))

    titulo('6d. El puntaje se muestra en todas las pantallas cuando cambia')
    D.reiniciar_bus()
    M2 = D.crear(cabeza, 'M2', 'M')
    D2 = D.crear(cabeza, 'D2', 'D')
    par = [M2, D2]
    D.correr(par, 800)
    jm = M2['juego']
    jm['cola'] = [(0, 2), (1, 2), (2, 2)]
    jm['largo'] = 3
    jm['rumbo'] = 1
    jm['manzana'] = (3, 2)
    jm['puntos'] = 3
    jm['hambre'] = 0
    D.correr(par, 800)
    _, im_m = microbit.display.cuadro('M2')
    _, im_d = microbit.display.cuadro('D2')
    ok(im_m == im_d == '4',
       'M y D muestran el puntaje nuevo a la vez: %r / %r' % (im_m, im_d))
    D.correr(par, 2400)
    pm2, _ = microbit.display.cuadro('M2')
    ok(len(pm2) >= 2,
       'y despues del destello volvieron al tablero (%d pixeles)' % len(pm2))

    # ---------------------------------------------------------------------
    titulo('7. El rol S no tiene tope, y llenar la pantalla es victoria')
    jS = S['nuevo_juego']()
    jS['puntos'] = 20
    jS['largo'] = 20
    jS['hambre'] = 0
    jS['cola'] = [(i % 5, i // 5) for i in range(20)]
    jS['rumbo'] = 1
    jS['manzana'] = ((jS['cola'][-1][0] + 1) % 5, jS['cola'][-1][1])
    S['avanzar'](jS)
    ok(jS['puntos'] == 21 and jS['estado'] == 'J',
       'S paso a %d puntos sin ganar: no tiene tope' % jS['puntos'])
    celdas = [(i % 5, i // 5) for i in range(25) if (i % 5, i // 5) != (4, 4)]
    celdas.remove((4, 3))
    celdas.append((4, 3))               # la cabeza va ultima
    jS['cola'] = celdas
    jS['largo'] = len(celdas)
    jS['manzana'] = (4, 4)
    jS['rumbo'] = 2                     # abajo: entra en la manzana
    jS['hambre'] = 0
    S['avanzar'](jS)
    ok(jS['estado'] == 'V' and jS['largo'] == 25,
       'comer la celda 25 llena la pantalla y gana, sin colgarse (largo %d)'
       % jS['largo'])

    # ---------------------------------------------------------------------
    titulo('8. Dos autoridades en el mismo grupo se detectan')
    D.reiniciar_bus()
    Ma = D.crear(cabeza, 'Ma', 'M')
    Mb = D.crear(cabeza, 'Mb', 'M')
    D.correr([Ma, Mb], 1600)
    ok(Ma['juego']['conflicto'] and Mb['juego']['conflicto'],
       'las dos marcaron conflicto')
    microbit.ACTUAL[0] = 'Ma'
    Ma['renderizar'](Ma['juego'])
    _, im = microbit.display.cuadro('Ma')
    ok(im == 'CONFUSED', 'y lo muestran en pantalla')

    titulo('9. Grupos distintos no se pisan')
    D.reiniciar_bus()
    M_g1 = D.crear(cabeza, 'Mg1', 'M', grupo=1)
    D_g2 = D.crear(cabeza, 'Dg2', 'D', grupo=2)
    D.correr([M_g1, D_g2], 1600)
    ok(D_g2['juego']['cuadro'] is None,
       'el D del grupo 2 no vio nada del grupo 1')
    ok(not M_g1['juego']['conflicto'],
       'y el M del grupo 1 no se confundio con el de al lado')

    titulo('10. Una config heredada de otra actividad no deja el equipo mudo')
    D.reiniciar_bus()
    X = D.crear(cabeza, 'X1', 'S')
    X['config'].set('role', 'C')        # rol de mbContador
    X['aplicar_config']()
    ok(X['config'].get('role') == X['ROLES'][0],
       'el rol "C" invalido volvio a %r' % X['config'].get('role'))

    titulo('11. Presupuesto de radio')
    ok(radio.MAXLEN[0] <= radio.LARGO_MAXIMO,
       'payload maximo observado: %d bytes de %d'
       % (radio.MAXLEN[0], radio.LARGO_MAXIMO))

    # ---------------------------------------------------------------------
    titulo('12. Partida larga al azar: cuelgues, excepciones, desbordes')
    D.reiniciar_bus()
    M3 = D.crear(cabeza, 'Mx', 'M')
    D3 = D.crear(cabeza, 'Dx', 'D')
    I3 = D.crear(cabeza, 'Ix', 'I')
    devs = [M3, D3, I3]
    estados = {}
    for _ in range(400):
        if random.random() < 0.25:
            microbit.button_a.apretar(random.choice(('Dx', 'Ix')))
        if random.random() < 0.05:
            microbit.accelerometer.sacudir('Mx')
        if M3['juego']['estado'] != 'J' and random.random() < 0.5:
            microbit.button_a.apretar('Dx')
        D.correr(devs, 200)
        e = M3['juego']['estado']
        estados[e] = estados.get(e, 0) + 1
        assert 0 <= M3['juego']['largo'] <= 25, \
            'largo fuera de rango: %d' % M3['juego']['largo']
        assert M3['juego']['puntos'] >= 0, \
            'puntaje negativo: %d' % M3['juego']['puntos']
    ok(True, '400 rondas sin excepciones ni cuelgues; estados: %r' % estados)
    ok(estados.get('V', 0) + estados.get('M', 0) > 0,
       'y la partida llego a un final alguna vez')

    print('')
    if FALLOS:
        print('FALLAN %d:' % len(FALLOS))
        for f in FALLOS:
            print('  - %s' % f)
        return 1
    print('TODO VERDE')
    return 0


if __name__ == '__main__':
    sys.exit(main())
