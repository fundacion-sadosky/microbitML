# Imports go at the top
from microbit import *

MIDE_0 = '90000:90000:90000:90000:90000'
MIDE_PI_4 = '90000:90000:90000:90000:99999'
MIDE_PI_8 = '90009:90090:90900:99000:90000'
MIDE_MENOS_PI_8 = '90009:09009:00909:00099:00009'


pantallasA = [MIDE_0, MIDE_PI_4]
pantallasB = [MIDE_PI_8, MIDE_MENOS_PI_8]

i = 0                       # una sola vez, antes del bucle
display.show(Image(pantallasA[i]))

# Code in a 'while True:' loop repeats forever
while True:
    if button_a.was_pressed():
        i = (i + 1) % len(pantallasA)
        display.show(Image(pantallasA[i]))
    if button_b.was_pressed():
        i = (i + 1) % len(pantallasB)
        display.show(Image(pantallasB[i]))

    sleep(20)

