"""Barridos de balance de mbSnake: no prueba que el codigo ande, mide si el
juego es parejo.

    python3 mbSnake/banco/balance.py            # la configuracion del archivo
    python3 mbSnake/banco/balance.py --barrido  # la tabla HAMBRE x BACKOFF
    python3 mbSnake/banco/balance.py --destreza # sensibilidad al pilotaje

El jugador manzana simulado juega OPTIMO: sacude siempre que puede, en
cuanto la cabeza esta a distancia 1. Los pilotos persiguen la manzana con
una destreza configurable. Ojo con una asimetria del simulador: el M
simulado VE todo, incluso mientras esta cegado, asi que no paga el costo
social de la ceguera. Un M humano juega peor que este.
"""
import random
import sys

import microbit
import dispositivos as D

PARTIDAS = 40
TURNOS_MAXIMOS = 500


def partida(cabeza, semilla, destreza=1.0, sacude=True, solo=False, **ajustes):
    """Devuelve (estado final, turnos jugados, sacudones).

    Un paso del bucle = un turno del juego, tomando la duracion del propio
    main.py: si se desfasa, el piloto simulado aprieta botones a destiempo
    y el balance medido no es el del juego."""
    random.seed(semilla)
    D.reiniciar_bus()
    if solo:
        devs = [D.crear(cabeza, 'S', 'S', **ajustes)]
    else:
        devs = [D.crear(cabeza, 'M', 'M', **ajustes),
                D.crear(cabeza, 'D', 'D', **ajustes),
                D.crear(cabeza, 'I', 'I', **ajustes)]
    autoridad = devs[0]
    j = autoridad['juego']
    turno_ms = autoridad['MS_TURNO']
    D.correr(devs, turno_ms)
    sacudones = 0
    for turno in range(TURNOS_MAXIMOS):
        D.pilotear(autoridad, j, devs, destreza=destreza, azar=random)
        if sacude and not solo:
            cab = j['cola'][-1] if j['cola'] else (0, 0)
            mz = j['manzana'] or (0, 0)
            if autoridad['distancia'](mz, cab) <= 1 and j['inhibido'] == 0:
                microbit.accelerometer.sacudir('M')
                sacudones += 1
        D.correr(devs, turno_ms)
        if j['estado'] != 'J':
            return j['estado'], turno + 1, sacudones
    return 'J', TURNOS_MAXIMOS, sacudones


def resumen(cabeza, etiqueta, n=PARTIDAS, **kw):
    res = [partida(cabeza, s, **kw) for s in range(n)]
    gana_m = sum(1 for e, t, k in res if e == 'M')
    gana_v = sum(1 for e, t, k in res if e == 'V')
    sin_fin = sum(1 for e, t, k in res if e == 'J')
    turnos = sorted(t for e, t, k in res)[n // 2]
    sacudones = sum(k for e, t, k in res) / float(n)
    print('  %-22s | %6d | %6d | %6d | %7d | %6.1f s | %8.1f'
          % (etiqueta, gana_m, gana_v, sin_fin, turnos, turnos * 0.75,
             sacudones))
    return gana_m, gana_v


def encabezado():
    print('  %-22s | gana M | gana V | sin fin | mediana | duracion | sacudones'
          % 'configuracion')
    print('  ' + '-' * 22 + '-+--------+--------+---------+---------+----------+----------')


def main():
    cabeza = D.preparar('--flash' in sys.argv)
    ns = D.crear(cabeza, 'sonda', 'M')
    hambre_actual = ns['HAMBRE_TURNOS']
    base_actual = ns['BACKOFF_BASE']
    print('mbSnake - balance  (%d partidas por fila, jugador manzana optimo)'
          % PARTIDAS)

    if '--destreza' in sys.argv:
        print('\nSensibilidad a la coordinacion de D e I '
              '(HAMBRE=%d, BASE=%d):' % (hambre_actual, base_actual))
        encabezado()
        for d in (0.6, 0.8, 1.0):
            resumen(cabeza, 'destreza %.0f%%' % (d * 100), destreza=d)
        return 0

    if '--barrido' in sys.argv:
        print('\nTabla HAMBRE x BACKOFF_BASE:')
        encabezado()
        for hambre in (6, 8, 10, 12):
            for base in (1, 2, 3, 4):
                resumen(cabeza, 'HAMBRE=%d BASE=%d' % (hambre, base),
                        HAMBRE_TURNOS=hambre, BACKOFF_BASE=base)
        return 0

    print('\nLa configuracion que esta en main.py (HAMBRE=%d, BASE=%d):'
          % (hambre_actual, base_actual))
    encabezado()
    resumen(cabeza, 'como esta', n=80)
    resumen(cabeza, 'si M no sacude nunca', sacude=False)
    print('\nRol S (solitario), sin jugador manzana:')
    encabezado()
    resumen(cabeza, 'solitario', solo=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
