# mbQbell — banco de pruebas

Corre mbQbell en la PC, sin micro:bits, simulando `microbit`, `radio` y
`machine`. Los cinco roles de una mesa conviven en un mismo proceso y se
hablan por un bus de radio falso, con un reloj falso que el banco adelanta:
miles de rondas tardan segundos y el resultado es reproducible.

```
python3 mbQbell/banco/prueba.py            # los fuentes maestros
python3 mbQbell/banco/prueba.py --flash    # el par minificado de flash/
```

`prueba.py` devuelve 0 si todo pasa y 1 si algo falla, así que sirve para CI.

## Qué verifica

1. Una ronda completa: cada jugador recibe **sólo** su bit, elige (y se arrepiente), sacude, y puntúan los dos equipos.
2. La tabla de victorias, en los 16 casos.
3. Que ninguna de las 16 estrategias clásicas deterministas pase del 75 %, y que la constante jugada por radio quede ahí.
4. Que el equipo cuántico, eligiendo según su bit, llegue a cos²(π/8) en cada uno de los cuatro casos, y que Alicia saque 0 y 1 mitad y mitad sea cual sea el bit de Beto (no hay señalización).
5. Que sin mirar el bit gane ≈ 68 %, y que con todos los ángulos en 0 vuelva al 75 %.
6. Que cada botón muestre su dibujo de ángulo, alternado con el bit.
7. Una verificación por cada "no" de la tabla de pares: nada sale sin elegir ni antes de sacudir, nada cambia después.
8. Que los reenvíos no sumen dos veces.
9. Que dos mesas en grupos distintos no se pisen.
10. Que se detecten dos árbitros en un grupo.
11. Que una configuración heredada de otra actividad vuelva a `R`.
12. Que con Pin1 a GND se alternen rol y grupo, A y B los cambien, un rebote de 30 ms no corte la configuración, se grabe **una** vez al soltar, lo apretado antes del cable no cuente, y la actividad recupere la pantalla. Y que `en_config()` sobreviva a un `is_touched()`.
13. Que la pantalla del árbitro separe 85 % de 75 %, y que sacudir ponga el puntaje a cero.
14. Que una ronda a medias no cuente y se avise.
15. Que 23 paquetes de basura no tumben a nadie.
16. 100 rondas jugadas con 30 % de paquetes perdidos, y después 800 acciones al azar.
17. Que ningún payload pase de 64 bytes.

Los jugadores simulados aprietan el botón y sacuden como una persona:
`jugar(m, roles, estrategia, rondas)` recibe la estrategia como una función
del rol y el bit.

`print()` es la consola serie del árbitro: `dispositivos.py` la junta en
`ns['SERIE']` para poder verificarla.

## Qué hay acá

| archivo | qué es |
|---|---|
| `microbit.py` | pantalla, botones, acelerómetro y reloj simulados, indexados por dispositivo. Pin1 es digital con pull-up, y el cable a GND y las pulsaciones se pueden programar para un momento del reloj, porque `config_rg()` bloquea |
| `radio.py` | el bus; verifica el límite de 64 bytes por paquete y de 10 en la cola |
| `machine.py` | `unique_id()` y nada más |
| `dispositivos.py` | corta el `while True:` de `main.py` y le corre el planificador a cada dispositivo |
| `prueba.py` | las verificaciones |

La cuenta del planificador está duplicada en `correr()` de
`dispositivos.py`: si cambia en `main.py`, hay que cambiarla acá.
