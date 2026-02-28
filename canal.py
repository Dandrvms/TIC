import random

def introducir_error_bit(flujo_bits, indice):
    """
    Cambia un bit específico (índice 0-based) en el flujo.
    Útil para pruebas controladas.
    """
    if indice < 0 or indice >= len(flujo_bits):
        raise ValueError("Índice fuera de rango")
    lista = list(flujo_bits)
    lista[indice] = '1' if lista[indice] == '0' else '0'
    return ''.join(lista)

def introducir_errores_aleatorios(flujo_bits, prob_error=0.1, semilla=None):
    """
    Introduce errores en cada bit con probabilidad prob_error.
    Si se proporciona semilla, los errores son reproducibles.
    """
    if semilla is not None:
        random.seed(semilla)
    nuevo = []
    for bit in flujo_bits:
        if random.random() < prob_error:
            nuevo.append('1' if bit == '0' else '0')
        else:
            nuevo.append(bit)
    return ''.join(nuevo)