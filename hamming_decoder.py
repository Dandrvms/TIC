def decodificar_hamming_74(bloque_7_bits):
    """
    Toma un bloque de 7 bits (cadena) y aplica corrección de errores Hamming (7,4).
    Retorna:
        - datos: 4 bits de información corregidos (cadena)
        - sindrome: valor entero del síndrome (0 si no hay error)
        - pos_error: posición del error corregido (1-7) o None
    """
    # Convertir a lista de enteros
    bits = [int(b) for b in bloque_7_bits]
    p1, p2, d1, p3, d2, d3, d4 = bits

    # Calcular síndrome (paridad)
    s1 = p1 ^ d1 ^ d2 ^ d4
    s2 = p2 ^ d1 ^ d3 ^ d4
    s3 = p3 ^ d2 ^ d3 ^ d4
    sindrome = (s3 << 2) | (s2 << 1) | s1  

    pos_error = None
    if sindrome != 0:
        # El síndrome indica la posición (1-indexada) del bit erróneo
        pos_error = sindrome   # índice 0-based
        indice = pos_error - 1
        bits[indice] ^= 1   # corregir
        # Actualizar variables (opcional, solo para retorno)
        p1, p2, d1, p3, d2, d3, d4 = bits

    datos = f"{d1}{d2}{d3}{d4}"
    return datos, sindrome, pos_error


def decodificar_canal(flujo_protegido, longitud_original):
    """
    Decodifica el flujo completo protegido con Hamming.
    - flujo_protegido: cadena de bits (múltiplo de 7)
    - longitud_original: número de bits del flujo comprimido antes del padding
    Retorna:
        - flujo_recuperado: flujo de bits original (sin padding)
        - lista_sindromes: síndromes de cada bloque
        - lista_errores: posiciones de error corregidas (None si no hubo)
    """
    if len(flujo_protegido) % 7 != 0:
        raise ValueError("El flujo protegido debe tener longitud múltiplo de 7.")

    bloques_7 = [flujo_protegido[i:i+7] for i in range(0, len(flujo_protegido), 7)]
    datos_corregidos = []
    sindromes = []
    errores = []

    for bloque in bloques_7:
        datos, s, pos = decodificar_hamming_74(bloque)
        datos_corregidos.append(datos)
        sindromes.append(s)
        errores.append(pos)

    flujo_completo = ''.join(datos_corregidos)
    flujo_original = flujo_completo[:longitud_original]   # quitar padding
    return flujo_original, sindromes, errores