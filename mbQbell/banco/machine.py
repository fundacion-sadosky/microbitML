"""Simulacion del modulo machine. Solo hace falta unique_id()."""

_n = [0]


def unique_id():
    _n[0] += 1
    return bytes([_n[0] % 256] * 8)
