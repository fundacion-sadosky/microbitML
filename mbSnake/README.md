🌐 [English](README.en.md)

# Snake

por Tomate Ruso



# Descripción

Clásico juego de la viborita, o los "lightcycles" de [TRON](https://es.wikipedia.org/wiki/Tron).
Si no te divertís con ésto, GAME OVER :)

Esta variante es MULTIJUGADOR, con estos roles:
1. víbora (D): un jugador puede girar la víbora solo a "su derecha"
1. víbora (I): un jugador puede girar la víbora solo a "su izquierda"
1. manzana (M): un jugador puede mover la manzana. Cuando eso sucede, la vívora se achica 2 secciones. Y M tendrá bloqueada su pantalla un tiempo.

Todos los jugadores ven la misma pantalla. El puntaje tien ésta dinámica:
	- arranca en 3
	- cada vez que la víbora come una manzana, suma un punto
	- cada vez que la vívora se muerde la cola, baja un punto y pierde el resto de la cola
	- gana la manzana si el puntaje llega a 0
	- gana la vívora si el puntaje llega a 6




El programa original fué escrito en Python para [BBC micro:bit](https://www.microbit.org/) durante el [curso de Robótica](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica), por iniciativa de Tomate Ruso. Está actualmente en constante evolución, para incorporar temas de Programación y Electrónica, por lo que se recomienda revisar  seguido éste repo. 

![lita jugando](README.d/snake_lita.png)

# Instalación rápida

- copiar el .hex a cada micro:bit

# Instalación completa

- abrir el editor de [Python de micro:bit](https://python.microbit.org)
- cliquear en "proyecto" y "abrir", elegir "microbitml.py" de éste repo. Al mensaje "Añadir módulo microbitml.py?" darle la confirmación.
- cliquear en "proyecto" y "abrir", elegir (dentro de mbSnake) el archivo "main.py" de éste repo. Al mensaje "sustituir código" darle la confirmación.
- ya puede emularse o bajar al hardware de la forma habitual


Notas sobre el hardware:
1. Escrito en Python para [BBC micro:bit v2](https://www.microbit.org/) (usaremos el parlantito, eventualmente), pero debería correr en cualquier versión de Micro:bit.


Notas sobre el software:
1. apuntamos a aprender Python [de verdad](https://microbit-micropython.readthedocs.io), la transpilación desde Makecode(R) no está soportada,  recomendamos https://python.microbit.org
2. la emulación hace tedioso jugar porque es molesto apretar los botones, tema a mejorar?


# Cómo jugar


1. apretá botonitos
2. tratá de pasar el récord actual:

![esperando que comience la obra](README.d/snake_teatro.png)
14 puntos!!

# Cómo colaborar

El autor original, Tomate Ruso, decidió publicar su trabajo como Software Libre (FLOSS), los canales de colaboración son los habituales.


# Licencia

[GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)  
(C) Tomate Ruso  
(C) [Robótica - AITEC - CNBA](https://www.cnba.uba.ar/novedades/inscripcion-al-curso-de-robotica)  
(C) 2025 [Fundación Sadosky](https://fundacionsadosky.org.ar/)
