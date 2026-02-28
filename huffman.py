import heapq
import sys
import math

# ---------------------------------------------------------
# CLASE NODO PARA EL ÁRBOL DE HUFFMAN
# ---------------------------------------------------------
class Nodo:
    def __init__(self, caracter, frecuencia):
        self.caracter = caracter
        self.frecuencia = frecuencia
        self.izquierda = None
        self.derecha = None

    # Método para que heapq sepa cómo comparar los nodos (por frecuencia de menor a mayor)
    def __lt__(self, otro):
        return self.frecuencia < otro.frecuencia

# ---------------------------------------------------------
# FUNCIONES DEL ALGORITMO DE HUFFMAN
# ---------------------------------------------------------
def construir_arbol_huffman(frecuencias):
    # Crear una cola de prioridad con los nodos iniciales (hojas)
    cola_prioridad = [Nodo(car, frec) for car, frec in frecuencias.items()]
    heapq.heapify(cola_prioridad) # Convierte la lista en un min-heap

    # Construir el árbol óptimo uniendo los dos nodos de menor frecuencia
    while len(cola_prioridad) > 1:
        izq = heapq.heappop(cola_prioridad)
        der = heapq.heappop(cola_prioridad)
        
        # Crear un nodo interno sumando las frecuencias
        nodo_interno = Nodo(None, izq.frecuencia + der.frecuencia)
        nodo_interno.izquierda = izq
        nodo_interno.derecha = der
        
        # Insertar el nuevo nodo en la cola
        heapq.heappush(cola_prioridad, nodo_interno)

    # El último nodo restante es la raíz del árbol
    return cola_prioridad[0]

def generar_codigos(nodo, codigo_actual="", dicc_codigos=None):
    if dicc_codigos is None:
        dicc_codigos = {}
        
    if nodo is not None:
        # Si es una hoja (tiene caracter), guardamos su código binario
        if nodo.caracter is not None:
            dicc_codigos[nodo.caracter] = codigo_actual
        
        # Recorrer hacia la izquierda agrega un '0', hacia la derecha un '1'
        generar_codigos(nodo.izquierda, codigo_actual + "0", dicc_codigos)
        generar_codigos(nodo.derecha, codigo_actual + "1", dicc_codigos)
        
    return dicc_codigos



def decodificar_huffman(flujo_bits, raiz):
    """
    Decodifica un flujo de bits usando el árbol de Huffman.
    Retorna el texto original.
    """

    if raiz.izquierda is None and raiz.derecha is None:
        return raiz.caracter * len(flujo_bits)

    texto = []
    nodo_actual = raiz
    for bit in flujo_bits:
            if bit == '0':
                nodo_actual = nodo_actual.izquierda
            else:
                nodo_actual = nodo_actual.derecha
            if nodo_actual.caracter is not None:
                texto.append(nodo_actual.caracter)
                nodo_actual = raiz
    return ''.join(texto)


def calcular_entropia(frecuencias):
    """
    Calcula la entropía de la fuente (en bits) a partir de un diccionario de frecuencias.
    """
    total = sum(frecuencias.values())
    entropia = 0.0
    for f in frecuencias.values():
        p = f / total
        entropia -= p * math.log2(p)

    return entropia

# ---------------------------------------------------------
# BLOQUE PRINCIPAL CON MANEJO DE ERRORES (TRY / EXCEPT)
# ---------------------------------------------------------
def main():
    try:
        # El usuario ingresa el valor en la terminal
        texto_original = input("Ingrese el texto a comprimir: ")
        
        # Validar si el texto está vacío (empty)
        if not texto_original:
            raise ValueError("El texto no puede estar vacío. Por favor, ingrese un mensaje válido.")

        # 1. Analizar la frecuencia de los caracteres
        frecuencias = {}
        for char in texto_original:
            frecuencias[char] = frecuencias.get(char, 0) + 1

        # Manejo de caso borde: si el texto tiene un solo tipo de caracter (ej. "aaaa")
        if len(frecuencias) == 1:
            caracter = list(frecuencias.keys())[0]
            diccionario = {caracter: "0"}
        else:
            # 2. Generar un árbol de Huffman óptimo
            arbol = construir_arbol_huffman(frecuencias)
            # Generar el diccionario de códigos
            diccionario = generar_codigos(arbol)

        # 3. Mostrar el "diccionario" de códigos resultantes
        print("\n--- DICCIONARIO DE HUFFMAN ---")
        for char, codigo in diccionario.items():
            # Representación legible para espacios
            char_display = "Espacio" if char == " " else char
            print(f"Caracter: '{char_display}' | Frecuencia: {frecuencias[char]} | Código: {codigo}")

        # Comprimir el texto para cálculos
        texto_comprimido = "".join([diccionario[char] for char in texto_original])

        # Calcular ahorro de espacio en comparación con ASCII (8 bits)
        bits_ascii = len(texto_original) * 8
        bits_huffman = len(texto_comprimido)
        porcentaje_ahorro = 100 - ((bits_huffman / bits_ascii) * 100)

        print("\n--- REPORTE DE COMPRESIÓN ---")
        print(f"Texto original: {texto_original}")
        print(f"Secuencia comprimida: {texto_comprimido}")
        print(f"Tamaño original (ASCII 8-bits): {bits_ascii} bits")
        print(f"Tamaño comprimido (Huffman): {bits_huffman} bits")
        print(f"Ahorro de espacio: {porcentaje_ahorro:.2f}%")

    except ValueError as e:
        # Captura errores de valor (como el texto vacío que lanzamos arriba)
        print(f"\n[Error de Valor]: {e}")
    except Exception as e:
        # Captura cualquier otro error inesperado
        print(f"\n[Error Inesperado]: Ocurrió un problema durante la ejecución: {e}")

if __name__ == "__main__":
    main()