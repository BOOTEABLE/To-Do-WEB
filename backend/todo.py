import os
import time
import json
from datetime import datetime

# Archivo de persistencia de datos (Requisito: Guardar como JSON)
ARCHIVO_JSON = "tareas.json"
tareas = []

def cargar_datos():
    """Carga las tareas desde el archivo JSON al iniciar."""
    global tareas
    if os.path.exists(ARCHIVO_JSON):
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as archivo:
            try:
                tareas = json.load(archivo)
            except json.JSONDecodeError:
                tareas = []

def guardar_datos():
    """Guarda la lista actual de tareas en el archivo JSON."""
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as archivo:
        json.dump(tareas, archivo, indent=4, ensure_ascii=False)

def limpiar_pantalla():
    """Limpia la consola para mantener una interfaz fluida."""
    os.system('cls' if os.name == 'nt' else 'clear')

def generar_id_marca_tiempo():
    """Genera un identificador único interno basado en la marca de tiempo."""
    return int(time.time() * 1000)

def crear_tarea():
    """C (Create): Añade una nueva tarea y guarda en JSON."""
    descripcion = input("\nIngresa la descripción de la nueva tarea: ").strip()
    if descripcion:
        nueva_tarea = {
            "id": generar_id_marca_tiempo(),
            "descripcion": descripcion,
            "completada": False,
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        tareas.append(nueva_tarea)
        guardar_datos()
        print("✅ Tarea creada con éxito.")
    else:
        print("⚠️ La descripción no puede estar vacía.")

def leer_tareas():
    """R (Read): Muestra las tareas con un índice simple (1, 2, 3...) para el usuario."""
    print("\n--- 📋 Descripción General de la Lista ---")
    total = len(tareas)
    completadas = sum(1 for t in tareas if t["completada"])
    pendientes = total - completadas
    print(f"Total: {total} | Completadas: {completadas} | Pendientes: {pendientes}\n")

    if not tareas:
        print("No hay tareas registradas actualmente.")
        return []
    
    # Se ordena internamente por ID para mantener contexto cronológico
    tareas.sort(key=lambda x: x["id"])
    
    # Se genera una lista de tareas con índice para mapeo intuitivo
    for index, tarea in enumerate(tareas):
        estado = "✅ Completada" if tarea["completada"] else "🕒 Pendiente"
        # Se muestra el índice [1], [2], etc., que es el "ID simplificado" para el usuario
        print(f"[{index + 1}] Creada: {tarea['fecha_creacion']}")
        print(f"    Descripción: {tarea['descripcion']}")
        print(f"    Estado: {estado}\n")
    
    return tareas

def actualizar_tarea():
    """U (Update): Modifica la descripción utilizando el ID simplificado (índice)."""
    lista_actual = leer_tareas()
    if not lista_actual:
        return
    try:
        idx_usuario = int(input("Ingresa el número [#] de la tarea a modificar: "))
        if 1 <= idx_usuario <= len(lista_actual):
            tarea = lista_actual[idx_usuario - 1]
            nueva_desc = input("Nueva descripción: ").strip()
            if nueva_desc:
                tarea["descripcion"] = nueva_desc
                guardar_datos()
                print("✅ Descripción actualizada.")
        else:
            print("❌ Número de tarea no encontrado.")
    except ValueError:
        print("⚠️ Ingresa un número válido.")

def completar_tarea_en_orden():
    """Completa tareas utilizando el ID simplificado, exigiendo orden cronológico."""
    lista_actual = leer_tareas()
    if not lista_actual:
        return
    try:
        idx_usuario = int(input("Ingresa el número [#] de la tarea a completar: "))
        if 1 <= idx_usuario <= len(lista_actual):
            tarea_seleccionada = lista_actual[idx_usuario - 1]
            
            # Validar que sea la pendiente más antigua
            tareas_pendientes = [t for t in lista_actual if not t["completada"]]
            if not tareas_pendientes:
                print("No hay tareas pendientes.")
                return
                
            tarea_mas_antigua = tareas_pendientes[0]
            
            if tarea_seleccionada["id"] != tarea_mas_antigua["id"]:
                print("⚠️ Para mantener el contexto, completa las tareas en orden.")
                # Buscamos el índice simplificado de la tarea más antigua para guiar al usuario
                idx_antigua = lista_actual.index(tarea_mas_antigua) + 1
                print(f"Por favor, completa primero la tarea #[{idx_antigua}] ('{tarea_mas_antigua['descripcion']}')")
                return

            tarea_seleccionada["completada"] = True
            guardar_datos()
            print("✅ Tarea marcada como completada.")
        else:
            print("❌ Número de tarea no encontrado.")
    except ValueError:
        print("⚠️ Ingresa un número válido.")

def eliminar_tarea_individual():
    """D (Delete): Elimina una tarea específica por su número simplificado."""
    global tareas
    lista_actual = leer_tareas()
    if not lista_actual:
        return
    try:
        idx_usuario = int(input("Ingresa el número [#] de la tarea a eliminar: "))
        if 1 <= idx_usuario <= len(lista_actual):
            tarea_a_eliminar = lista_actual[idx_usuario - 1]
            tareas = [t for t in tareas if t["id"] != tarea_a_eliminar["id"]]
            guardar_datos()
            print("✅ Tarea eliminada.")
        else:
            print("❌ Número no encontrado.")
    except ValueError:
        print("⚠️ Ingresa un número válido.")

def gestionar_eliminacion_pendientes():
    """
    Submenú para eliminar tareas pendientes.
    Permite borrar todas, una selección (ej. 1,3) o rangos (ej. 1-3).
    """
    global tareas
    lista_actual = leer_tareas()
    if not lista_actual:
        return
        
    pendientes = [t for t in lista_actual if not t["completada"]]
    if not pendientes:
        print("No hay tareas pendientes para eliminar.")
        return

    print("\nOpciones de eliminación de tareas pendientes:")
    print(" - 'todas' : Elimina todas las pendientes.")
    print(" - '1,3,5' : Elimina índices específicos (separados por coma).")
    print(" - '1-3'   : Elimina un rango de índices.")
    
    seleccion = input("Ingresa tu elección: ").strip().lower()
    
    ids_a_eliminar = set()
    
    try:
        if seleccion == 'todas':
            ids_a_eliminar = {t["id"] for t in pendientes}
        elif '-' in seleccion: # Manejo de rangos (ej. 1-3)
            inicio, fin = map(int, seleccion.split('-'))
            for i in range(inicio, fin + 1):
                if 1 <= i <= len(lista_actual) and not lista_actual[i-1]["completada"]:
                    ids_a_eliminar.add(lista_actual[i-1]["id"])
        elif ',' in seleccion: # Manejo de selección múltiple (ej. 1,3)
            indices = map(int, seleccion.split(','))
            for i in indices:
                if 1 <= i <= len(lista_actual) and not lista_actual[i-1]["completada"]:
                    ids_a_eliminar.add(lista_actual[i-1]["id"])
        else: # Un solo número ingresado
            idx = int(seleccion)
            if 1 <= idx <= len(lista_actual) and not lista_actual[idx-1]["completada"]:
                ids_a_eliminar.add(lista_actual[idx-1]["id"])
                
        if ids_a_eliminar:
            tareas = [t for t in tareas if t["id"] not in ids_a_eliminar]
            guardar_datos()
            print(f"✅ Se han eliminado {len(ids_a_eliminar)} tareas pendientes.")
        else:
            print("❌ No se seleccionaron tareas válidas/pendientes para eliminar.")
            
    except ValueError:
        print("⚠️ Formato incorrecto. Usa 'todas', '1,3' o '1-3'.")

def borrar_listas_terminadas():
    """Borra masivamente todas las tareas que ya están completadas."""
    global tareas
    longitud_inicial = len(tareas)
    tareas = [t for t in tareas if not t["completada"]]
    eliminadas = longitud_inicial - len(tareas)
    if eliminadas > 0:
        guardar_datos()
        print(f"✅ Se han borrado {eliminadas} tareas terminadas.")
    else:
        print("No hay tareas terminadas para borrar.")

def mostrar_menu():
    """Menú principal interactivo."""
    print("\n" + "="*55)
    print(" 🛠️  GESTOR DE TAREAS (PERSISTENTE EN JSON)  🛠️ ")
    print("="*55)
    print("[1] 📝 Crear tarea")
    print("[2] 📖 Ver tareas (Lectura e índices simples)")
    print("[3] ✏️  Actualizar tarea")
    print("[4] ✔️  Completar tarea (Obligatorio en orden)")
    print("[5] ❌ Eliminar una tarea individual")
    print("[6] 🧹 Eliminar tareas pendientes (Todas/Rangos/Selec)")
    print("[7] 🗑️  Borrar listas de tareas terminadas")
    print("[8] 🚪 Salir")
    print("="*55)
    return input("Selecciona una opción: ")

def main():
    """Función principal del script."""
    cargar_datos() # Carga el archivo JSON al iniciar
    limpiar_pantalla()
    while True:
        opcion = mostrar_menu()
        
        if opcion == "1":
            crear_tarea()
        elif opcion == "2":
            leer_tareas()
        elif opcion == "3":
            actualizar_tarea()
        elif opcion == "4":
            completar_tarea_en_orden()
        elif opcion == "5":
            eliminar_tarea_individual()
        elif opcion == "6":
            gestionar_eliminacion_pendientes()
        elif opcion == "7":
            borrar_listas_terminadas()
        elif opcion == "8":
            # Guarda datos una vez más por seguridad antes de salir
            guardar_datos()
            break
        else:
            print("\n⚠️ Opción no válida. Intenta de nuevo.")
        
        input("\nPresiona ENTER para continuar...")
        limpiar_pantalla()

if __name__ == "__main__":
    main()