def dividir_en_bloques(flujo_bits, tamano_bloque=4):
    """
    Toma el flujo de bits comprimido y lo divide en bloques de 4 bits.
    Si el último bloque tiene menos de 4 bits, se rellena con ceros (padding).
    """
    bloques = []
    # Recorrer el flujo de bits saltando de 4 en 4
    for i in range(0, len(flujo_bits), tamano_bloque):
        bloque = flujo_bits[i:i+tamano_bloque]
        
        # Si el bloque es menor a 4 bits, lo rellenamos con '0's al final
        if len(bloque) < tamano_bloque:
            bloque = bloque.ljust(tamano_bloque, '0')
            
        bloques.append(bloque)
    return bloques

def calcular_hamming_74(bloque_4_bits):
    """
    Toma un bloque de 4 bits (datos) y calcula los 3 bits de paridad
    para retornar un bloque de 7 bits protegido (Código de Hamming 7,4).
    
    Posiciones en el bloque final (1 a 7):
    P1, P2, D1, P3, D2, D3, D4
    1   2   3   4   5   6   7
    """
    # Extraer los bits de datos y convertirlos a enteros para operaciones lógicas (XOR)
    d1 = int(bloque_4_bits[0])
    d2 = int(bloque_4_bits[1])
    d3 = int(bloque_4_bits[2])
    d4 = int(bloque_4_bits[3])

    # Cálculo de los bits de paridad (Paridad Par)
    # El operador '^' en Python realiza la operación lógica XOR
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4

    # Ensamblar el bloque de 7 bits como una cadena de texto
    bloque_7_bits = f"{p1}{p2}{d1}{p3}{d2}{d3}{d4}"
    
    return bloque_7_bits

def codificar_canal(flujo_bits_comprimido):
    """
    Función principal del módulo que integra la división y la codificación.
    """
    try:
        # Validar que el flujo no esté vacío
        if not flujo_bits_comprimido:
            raise ValueError("El flujo de bits recibido está vacío.")
            
        # 1. Dividir en bloques de 4 bits
        bloques_datos = dividir_en_bloques(flujo_bits_comprimido)
        
        bloques_codificados = []
        
        # 2. Aplicar Hamming (7,4) a cada bloque
        for bloque in bloques_datos:
            bloque_protegido = calcular_hamming_74(bloque)
            bloques_codificados.append(bloque_protegido)
            
        # Unir todos los bloques de 7 bits en una sola cadena final
        flujo_bits_protegido = "".join(bloques_codificados)
        
        return bloques_datos, bloques_codificados, flujo_bits_protegido

    except ValueError as e:
        print(f"\n[Error en Codificación de Canal]: {e}")
        return None, None, None
    except Exception as e:
        print(f"\n[Error Inesperado]: {e}")
        return None, None, None

# ---------------------------------------------------------
# PRUEBA DEL MÓDULO (Simulación de conexión con el Módulo A)
# ---------------------------------------------------------
if __name__ == "__main__":
    print("--- PRUEBA DEL MÓDULO DE CODIFICACIÓN DE CANAL ---")
    
    # Simulamos un flujo de bits que provendría del Módulo de Huffman (ej. 10 bits)
    # Como son 10 bits, se dividirán en bloques de 4: "1011", "0010", y "11" (que se rellenará a "1100")
    flujo_simulado = "1011001011" 
    
    print(f"Flujo de bits original (desde Huffman): {flujo_simulado}")
    
    bloques_4, bloques_7, flujo_final = codificar_canal(flujo_simulado)
    
    if flujo_final:
        print("\nTransformación paso a paso:")
        for i in range(len(bloques_4)):
            print(f"Bloque {i+1}: Datos [{bloques_4[i]}] -> Hamming (7,4) [{bloques_7[i]}]")
            
        print(f"\nFlujo de bits protegido listo para transmitir: {flujo_final}")
        print(f"Tamaño original: {len(flujo_simulado)} bits")
        print(f"Tamaño protegido: {len(flujo_final)} bits (Se añadió redundancia)")