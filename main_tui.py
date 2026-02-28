# main_tui.py
import sys
import math
import random
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import print as rprint


import huffman
import hamming
import hamming_decoder
import canal

console = Console()

def mostrar_resultados(original, frecuencias, arbol, codigos, comprimido,
                       protegido, longitud_original, con_errores,
                       recuperado_hamming, texto_final, entropia,
                       sindromes, errores):
    """Muestra todos los pasos en paneles y tablas con Rich."""
    console.print(Panel.fit("[bold cyan]SISTEMA DE COMUNICACIÓN DIGITAL CONFIABLE[/bold cyan]"))

    # Texto original
    console.print(Panel(f"[green]Texto original:[/green] {original}", title="Entrada"))

    # Tabla de frecuencias y códigos
    tabla = Table(title="Análisis de Frecuencia y Códigos Huffman")
    tabla.add_column("Carácter", justify="center")
    tabla.add_column("Frecuencia", justify="center")
    tabla.add_column("Código", justify="center")
    for car, freq in frecuencias.items():
        display = "Espacio" if car == " " else car
        tabla.add_row(display, str(freq), codigos[car])
    console.print(tabla)

    console.print(f"[yellow]Entropía de la fuente:[/yellow] {entropia:.4f} bits")

    # Compresión
    console.print(Panel(f"[cyan]Flujo comprimido (Huffman):[/cyan] {comprimido}"))
    console.print(f"Longitud original (ASCII): {len(original)*8} bits")
    console.print(f"Longitud comprimida: {len(comprimido)} bits")
    ahorro = 100 - (len(comprimido) / (len(original)*8) * 100)
    console.print(f"[green]Ahorro de espacio: {ahorro:.2f}%[/green]")

    # Codificación de canal
    console.print(Panel(f"[cyan]Flujo protegido (Hamming 7,4):[/cyan] {protegido}"))
    console.print(f"Longitud con redundancia: {len(protegido)} bits")

    # Simulación de errores
    console.print(Panel(f"[red]Flujo con errores:[/red] {con_errores}"))

    # Decodificación Hamming
    console.print("[bold magenta]--- Decodificación de Canal ---[/bold magenta]")
    for i, (s, e) in enumerate(zip(sindromes, errores)):
        estado = f"Síndrome: {s:03b}" if s != 0 else "Sin error"
        if e is not None:
            estado += f" → Error corregido en bit {e} del bloque"  # e es posición 1-indexada
        console.print(f"Bloque {i+1}: {estado}")

    console.print(f"[cyan]Flujo recuperado tras corrección:[/cyan] {recuperado_hamming}")
    console.print(f"Longitud original (sin padding): {longitud_original} bits")

    # Decodificación Huffman
    console.print(Panel(f"[green]Texto final recuperado:[/green] {texto_final}"))

    # Verificación
    if texto_final == original:
        console.print("[bold green]✓ ÉXITO: El texto recuperado coincide con el original.[/bold green]")
    else:
        console.print("[bold red]✗ ERROR: El texto no coincide.[/bold red]")

def procesar_texto(texto, indice_error=None, prob_error=None):
    """Procesa un texto completo: codifica, introduce error (opcional), decodifica y retorna resultados."""
    # 1. Frecuencias
    frecuencias = {}
    for c in texto:
        frecuencias[c] = frecuencias.get(c, 0) + 1

    # Entropía
    entropia = huffman.calcular_entropia(frecuencias)

    # 2. Árbol y códigos Huffman
    if len(frecuencias) == 1:
        # Caso especial de un solo carácter
        arbol = huffman.Nodo(texto[0], frecuencias[texto[0]])
        codigos = {texto[0]: "0"}
    else:
        arbol = huffman.construir_arbol_huffman(frecuencias)
        codigos = huffman.generar_codigos(arbol)

    # 3. Comprimir
    comprimido = ''.join(codigos[c] for c in texto)
    longitud_original = len(comprimido)

    # 4. Codificación de canal (Hamming)
    bloques_4, bloques_7, protegido = hamming.codificar_canal(comprimido)
    if protegido is None:
        console.print("[red]Error en codificación de canal[/red]")
        return

    # 5. Introducir error (si se especifica)
    if prob_error is not None:
        # Error aleatorio con probabilidad
        con_errores = canal.introducir_errores_aleatorios(protegido, prob_error)
    elif indice_error is not None:
        # Error en posición específica
        con_errores = canal.introducir_error_bit(protegido, indice_error)
    else:
        con_errores = protegido   # sin errores

    # 6. Decodificación de canal
    recuperado_hamming, sindromes, errores = hamming_decoder.decodificar_canal(
        con_errores, longitud_original
    )

    # 7. Decodificación Huffman
    texto_final = huffman.decodificar_huffman(recuperado_hamming, arbol)

    return (texto, frecuencias, arbol, codigos, comprimido, protegido,
            longitud_original, con_errores, recuperado_hamming, texto_final,
            entropia, sindromes, errores)

def ejecutar_evento(texto, nombre_evento, indice_error=None, prob_error=None):
    """Procesa y muestra un evento."""
    console.rule(f"[bold]{nombre_evento}")
    resultado = procesar_texto(texto, indice_error, prob_error)
    if resultado:
        mostrar_resultados(*resultado)

def main():
    while True:
        console.print("\n[bold cyan]MENÚ PRINCIPAL[/bold cyan]")
        console.print("1. Ejecutar casos predefinidos (Eventos 1, 2 y 3)")
        console.print("2. Ingresar texto personalizado")
        console.print("3. Salir")
        opcion = Prompt.ask("Seleccione una opción", choices=["1", "2", "3"])

        if opcion == "1":
            # Casos predefinidos
            casos = [
                ("aaaaabbbbb", "Evento 1 - Redundancia Alta"),
                ("Proyecto TIC", "Evento 2 - Texto Natural"),
                ("Error Test", "Evento 3 - Ruido Crítico")
            ]
            for texto, nombre in casos:
                if "Crítico" in nombre:
                    # Introducir error en la posición 2 (tercer bit, 0-indexado)
                    ejecutar_evento(texto, nombre, indice_error=2)
                else:
                    ejecutar_evento(texto, nombre, indice_error=None)
                console.print("\n" + "="*80 + "\n")
        elif opcion == "2":
            texto_usuario = Prompt.ask("Ingrese el texto a procesar")
            if not texto_usuario:
                console.print("[red]El texto no puede estar vacío.[/red]")
                continue
            # Preguntar tipo de error
            console.print("\n¿Desea introducir un error?")
            console.print("1. Sin error")
            console.print("2. Error en posición específica")
            console.print("3. Error aleatorio con probabilidad")
            error_op = Prompt.ask("Seleccione", choices=["1", "2", "3"])

            indice_error = None
            prob_error = None
            if error_op == "2":
                # Pedir posición (0-indexado o 1-indexado? Usaremos 1-indexado para el usuario)
                pos = Prompt.ask("Ingrese la posición del bit a alterar (1-indexado, empezando desde 1)")
                try:
                    pos = int(pos) - 1
                    if pos < 0:
                        raise ValueError
                    indice_error = pos
                except:
                    console.print("[red]Posición inválida. Se usará sin error.[/red]")
                    indice_error = None
            elif error_op == "3":
                prob = Prompt.ask("Ingrese la probabilidad de error (0.0 a 1.0)", default="0.1")
                try:
                    prob_error = float(prob)
                    if prob_error < 0 or prob_error > 1:
                        raise ValueError
                except:
                    console.print("[red]Probabilidad inválida. Se usará 0.1.[/red]")
                    prob_error = 0.1

            ejecutar_evento(texto_usuario, "Texto personalizado", indice_error, prob_error)
            console.print("\n" + "="*80 + "\n")
        elif opcion == "3":
            console.print("[yellow]Saliendo...[/yellow]")
            break

if __name__ == "__main__":
    main()