# mbSnake — banco de pruebas

Corre mbSnake en la PC, sin micro:bits, simulando `microbit`, `radio` y
`machine`. Varios dispositivos conviven en el mismo proceso y se hablan por
un bus de radio falso, con un reloj falso que el banco adelanta: 400 turnos
de juego tardan milisegundos y el resultado es reproducible.

```
python3 mbSnake/banco/prueba.py            # 43 verificaciones de comportamiento
python3 mbSnake/banco/prueba.py --flash    # las mismas, contra mbSnake/flash/
python3 mbSnake/banco/balance.py           # el juego es parejo?
python3 mbSnake/banco/balance.py --barrido # tabla HAMBRE x BACKOFF_BASE
python3 mbSnake/banco/balance.py --destreza # sensibilidad al pilotaje
```

`prueba.py` devuelve 0 si todo pasa y 1 si algo falla, así que sirve para CI.

No hay copias de los fuentes: el banco lee [`../main.py`](../main.py) y
[`../../microbitml.py`](../../microbitml.py) de donde viven, así que siempre
prueba el código actual. Con `--flash` lee el par minificado de
[`../flash/`](../flash/), que es el que realmente se sube al micro:bit — vale
la pena correr las dos, porque son dos archivos distintos.

## Qué hay acá

| archivo | qué es |
|---|---|
| `microbit.py` | pantalla, botones, acelerómetro y reloj simulados, indexados por dispositivo |
| `radio.py` | el bus; verifica el límite de 64 bytes por paquete y de 10 en la cola |
| `machine.py` | `unique_id()` y nada más |
| `dispositivos.py` | arma dispositivos y corre el planificador; `pilotear()` simula jugadores |
| `prueba.py` | las 43 verificaciones de comportamiento |
| `balance.py` | los barridos que calibran el juego |

## Por qué existe

Encontró cosas que no se ven leyendo el código:

- La victoria por "pantalla llena" era **código muerto**: `celda_libre()` se
  llama cuando la cola todavía no creció, así que nunca devolvía `None`.
- El jugador manzana **no podía ganar** con el puntaje desacoplado del largo:
  0 de 120 partidas. De ahí salió el mecanismo del hambre.
- Un **off-by-one** en el hambre: el turno en que comía también contaba como
  turno sin comer, y el castigo llegaba uno antes de lo que dice la regla.
- Que el destello del puntaje y el reloj del hambre **se multiplican**: con
  hambre cada 6 turnos y destello de 2, el tablero pasaba un tercio de la
  partida tapado por un número.

Y confirmó una afirmación que estaba escrita como corazonada: en el toro, una
víbora de largo 6 en línea recta se muerde, y una de 5 sobrevive.

## Dos cosas a tener en cuenta

**Si cambia el planificador de `main.py`, hay que cambiar `correr()`.** El
banco corta el `while True` final y reimplementa esa cuenta: es la única
lógica duplicada. `dispositivos.py` aborta con un mensaje claro si no
reconoce el loop.

**El jugador manzana simulado ve todo, incluso mientras está cegado.** No
paga el costo social de la ceguera, que es justamente para que tenga que
preguntarle a los demás dónde está la víbora. Un M humano juega peor que
este, así que el balance medido lo favorece más de lo que se verá en el aula.
