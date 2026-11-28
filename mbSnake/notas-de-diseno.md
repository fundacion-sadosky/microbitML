# mbSnake — notas de diseño

Este archivo guarda la explicación de la actividad y las mediciones que la
calibraron. Vive afuera de `main.py` por una razón técnica: el editor de
python.microbit.org guarda el **código fuente tal cual** en el sistema de
archivos del micro:bit, comentarios incluidos, y hay unos 30 KB en total para
`main.py` más `microbitml.py`. El encabezado didáctico pesaba 4,5 KB y hacía
fallar la generación del `.hex` con *"there is no space left"*.

El que quiera entender el juego, lee esto. El micro:bit no necesita leerlo.

---


**mbSnake** - la viborita repartida entre varias manos
derivado del Snake de Tomate Ruso
https://github.com/INFOCNBA/snake

historial de versiones:
v250821 - original de Tomate Ruso
v250827 - comezamos a colaborar en el curso (solucionamos bug de puntaje)
v251126 - movemos la manzana
v261126 - multijugador sobre microbitml: roles S/D/I/M, pared toroidal,
          puntaje acoplado al largo, planificador cooperativo

--- Que hace esta actividad? ---

El Snake de siempre, pero el control esta REPARTIDO entre tres personas,
y ninguna puede jugar sola:

  Rol D -> solo puede girar la vibora a SU DERECHA
  Rol I -> solo puede girar la vibora a SU IZQUIERDA
  Rol M -> solo puede mover la manzana (sacudiendo el micro:bit)
  Rol S -> "Solitario": juega solo, con los dos giros, sin jugador manzana

Las tres (o cuatro) pantallas muestran LO MISMO al mismo tiempo: hay un solo
juego. Uno de los dispositivos (M, o S si juega solo) es la AUTORIDAD: es el
unico que calcula el juego, y le manda el resultado a los demas por radio.
Los otros solo dibujan lo que reciben y le piden giros a la autoridad.

Para doblar a la izquierda, el rol D tiene que dar TRES DERECHAS... o
pedirle al compañero que lo haga. La cooperacion no es una virtud en este
juego: es su fisica.

--- Puntaje y largo son DOS cosas distintas ---

El PUNTAJE dice quien va ganando:

  arranca en 3
  come una manzana         -> +1 punto
  se muerde la cola        -> -1 punto
  llega a 0                -> gana la manzana
  llega a 6                -> gana la vibora   (en rol S no hay tope)

El LARGO de la vibora es otra cosa, y NO es el puntaje:

  come una manzana         -> +1 seccion
  le mueven la manzana     -> -2 secciones     (el puntaje no se toca)

Que el sacudon acorte la vibora NO es un castigo para D e I: es su premio
de consuelo por haber perdido la presa. Una vibora corta se pilotea mejor
y es mas dificil que se muerda. Por eso el sacudon es un CANJE y no un
arma: M les niega el punto, pero les regala maniobrabilidad.

Como el puntaje ya no se lee en el largo del bicho, cuando cambia se
muestra un instante en las tres pantallas a la vez.

--- La pared no mata: envuelve ---

El tablero es un TORO: el que sale por la derecha entra por la izquierda.
Eso tiene una consecuencia que no diseñamos, salio sola: en un anillo de 5
celdas la cabeza vuelve a donde estuvo 5 turnos antes, asi que una vibora
de largo 6 que va en linea recta SE MUERDE. Justo al llegar al puntaje que
gana, hay que doblar... y doblar es cosa de dos.

--- Nada bloquea ---

No hay sleep() largos ni esperas ocupadas. Un planificador cooperativo
llama a cada tarea cuando le toca, mirando el reloj con running_time().
No hay hilos ni interrupciones y por eso mismo no hay nada que sincronizar.

--- El HAMBRE: la via de victoria del jugador manzana ---

El sacudon no resta puntos, asi que sin hambre M no tenia forma de ganar:
medido, 0 de 120 partidas. Peor: como acortar es un premio, sacudir
trabajaba en contra de la unica via de victoria (morderse requiere estar
larga). Con el hambre, negar la presa SI le sirve a M, y el achique sigue
siendo el premio de consuelo de D e I.

Balanceado en el simulador, 80 partidas por fila, con un jugador manzana
que sacude siempre que puede:

  HAMBRE  BASE   gana M   gana V   duracion   sacudones   M ciego
     8      3      41       39      38 s        10,3        36%   <- elegido
     9      3      31       49      44 s        11,6        36%
    11      2      39       41      47 s        18,3        43%
     8      2      68       12      35 s        12,2        42%

Y lo mas interesante para la clase: el juego es MUY sensible a lo bien que
se coordinen D e I. Con los mismos numeros, variando solo la destreza de
los pilotos:

  pilotos al 60% de destreza -> gana M 75 de 80
  pilotos al 80%              -> gana M 58 de 80
  pilotos al 100%             -> gana M 41 de 80

El punto de equilibrio ES la curva de aprendizaje: al principio gana
siempre la manzana, y la vibora empieza a ganar cuando los dos pilotos
aprenden a hablarse. No hubo que diseñar eso, salio del reparto de control.

Licencia: [GPL v2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
(C) Tomate Ruso
(C) [Robotica - AITEC - CNBA](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica)
(C) 2025 - [Fundacion Sadosky](https://fundacionsadosky.org.ar/)


