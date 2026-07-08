from dataclasses import dataclass
from collections import deque
from typing import Deque, List, Optional, Tuple


# ============================================================
# SIMULADOR FCFS CON:
# - Cola de RAM
# - Cola de Procesos Listos
# - Cola de Operaciones de Entrada/Salida
#
# Este código NO pide capacidad de RAM ni memoria requerida,
# porque en la tabla del ejercicio no existen esos datos.
#
# Datos que pide por proceso:
# - Tiempo de llegada
# - TR CPU
# - O E/S: momento en el que entra a Entrada/Salida
# - Duración de la operación de Entrada/Salida
#
# Ejemplo:
# TR CPU = 6
# O E/S = 4
# Duración E/S = 6
#
# Significa:
# El proceso ejecuta 4 ms en CPU,
# luego pasa 6 ms en Entrada/Salida,
# luego vuelve al CPU para ejecutar los 2 ms restantes.
# ============================================================


@dataclass
class Proceso:
    pid: str
    llegada: int
    tr_cpu: int
    momento_io: int
    duracion_io: int
    rafagas: List[Tuple[str, int]]

    indice_rafaga: int = 0
    restante: int = 0

    inicio_primera_vez: Optional[int] = None
    fin: Optional[int] = None

    espera_listos: int = 0
    espera_io: int = 0

    estado: str = "NUEVO"


def pedir_entero(mensaje: str, minimo: Optional[int] = None, maximo: Optional[int] = None) -> int:
    while True:
        try:
            valor = int(input(mensaje))

            if minimo is not None and valor < minimo:
                print(f"Error: el valor debe ser mayor o igual a {minimo}.")
                continue

            if maximo is not None and valor > maximo:
                print(f"Error: el valor debe ser menor o igual a {maximo}.")
                continue

            return valor

        except ValueError:
            print("Error: ingresa un número entero válido.")


def construir_rafagas(tr_cpu: int, momento_io: int, duracion_io: int) -> List[Tuple[str, int]]:
    """
    Construye las ráfagas del proceso.

    Caso sin E/S:
        CPU completo

    Caso con E/S:
        CPU antes de E/S
        E/S
        CPU restante
    """

    if momento_io == 0:
        return [("CPU", tr_cpu)]

    cpu_antes_io = momento_io
    cpu_despues_io = tr_cpu - momento_io

    return [
        ("CPU", cpu_antes_io),
        ("ES", duracion_io),
        ("CPU", cpu_despues_io)
    ]


def pedir_procesos() -> List[Proceso]:
    print("\n========== INGRESO DE PROCESOS ==========")

    cantidad = pedir_entero("Cantidad de procesos: ", minimo=1)

    procesos: List[Proceso] = []

    for i in range(1, cantidad + 1):
        pid = f"P{i}"

        print(f"\n---------- {pid} ----------")

        llegada = pedir_entero("Tiempo de llegada (ms): ", minimo=0)

        tr_cpu = pedir_entero("TR CPU (ms): ", minimo=1)

        print("O E/S significa: después de cuántos ms de CPU el proceso pasa a Entrada/Salida.")
        print("Si el proceso NO tiene Entrada/Salida, escribe 0.")

        while True:
            momento_io = pedir_entero("O E/S (ms de ejecución, 0 si no tiene): ", minimo=0)

            if momento_io == 0:
                duracion_io = 0
                break

            if momento_io >= tr_cpu:
                print("Error: O E/S debe ser menor que TR CPU.")
                print("Ejemplo: si TR CPU es 6, O E/S puede ser 1, 2, 3, 4 o 5.")
                continue

            duracion_io = pedir_entero("Duración de la operación de E/S (ms): ", minimo=1)
            break

        rafagas = construir_rafagas(tr_cpu, momento_io, duracion_io)

        proceso = Proceso(
            pid=pid,
            llegada=llegada,
            tr_cpu=tr_cpu,
            momento_io=momento_io,
            duracion_io=duracion_io,
            rafagas=rafagas
        )

        procesos.append(proceso)

    return procesos


def mostrar_cola_simple(cola: Deque[Proceso]) -> str:
    if not cola:
        return "vacía"

    return " -> ".join(p.pid for p in cola)


def mostrar_cola_ram(cola_ram: Deque[Proceso]) -> str:
    if not cola_ram:
        return "vacía"

    return " -> ".join(f"{p.pid}({p.estado})" for p in cola_ram)


def mostrar_proceso_actual(proceso: Optional[Proceso], nombre_recurso: str) -> str:
    if proceso is None:
        return f"{nombre_recurso}: libre"

    return f"{nombre_recurso}: {proceso.pid}, restante={proceso.restante} ms"


def agregar_a_gantt(gantt: List[List], tiempo: int, etiqueta: str) -> None:
    """
    Agrega información al diagrama de Gantt.
    Si el mismo proceso sigue ejecutándose, se extiende el bloque.
    """

    if not gantt or gantt[-1][2] != etiqueta:
        gantt.append([tiempo, tiempo + 1, etiqueta])
    else:
        gantt[-1][1] = tiempo + 1


def quitar_de_ram(cola_ram: Deque[Proceso], proceso: Proceso) -> None:
    """
    Elimina un proceso de la Cola de RAM cuando finaliza.
    """

    try:
        cola_ram.remove(proceso)
    except ValueError:
        pass


def imprimir_gantt(gantt: List[List], titulo: str) -> None:
    print(f"\n========== {titulo} ==========")

    if not gantt:
        print("No hay datos.")
        return

    linea_procesos = ""
    linea_tiempos = ""

    for inicio, fin, etiqueta in gantt:
        bloque = f"| {etiqueta} "
        linea_procesos += bloque
        linea_tiempos += f"{inicio:<{len(bloque)}}"

    linea_procesos += "|"
    linea_tiempos += str(gantt[-1][1])

    print(linea_procesos)
    print(linea_tiempos)


def imprimir_resultados(procesos: List[Proceso]) -> None:
    print("\n========== TABLA FINAL DE RESULTADOS ==========")

    encabezado = (
        f"{'Proceso':<10}"
        f"{'Llegada':<10}"
        f"{'TR CPU':<10}"
        f"{'O E/S':<10}"
        f"{'Dur. E/S':<12}"
        f"{'Inicio':<10}"
        f"{'Fin':<10}"
        f"{'Retorno':<10}"
        f"{'Respuesta':<12}"
        f"{'Esp.Listos':<13}"
        f"{'Esp.E/S':<10}"
    )

    print(encabezado)
    print("-" * len(encabezado))

    suma_retorno = 0
    suma_respuesta = 0
    suma_espera_listos = 0
    suma_espera_io = 0

    for p in procesos:
        retorno = p.fin - p.llegada
        respuesta = p.inicio_primera_vez - p.llegada

        suma_retorno += retorno
        suma_respuesta += respuesta
        suma_espera_listos += p.espera_listos
        suma_espera_io += p.espera_io

        print(
            f"{p.pid:<10}"
            f"{p.llegada:<10}"
            f"{p.tr_cpu:<10}"
            f"{p.momento_io:<10}"
            f"{p.duracion_io:<12}"
            f"{p.inicio_primera_vez:<10}"
            f"{p.fin:<10}"
            f"{retorno:<10}"
            f"{respuesta:<12}"
            f"{p.espera_listos:<13}"
            f"{p.espera_io:<10}"
        )

    n = len(procesos)

    print("\n========== PROMEDIOS ==========")
    print(f"Tiempo promedio de retorno: {suma_retorno / n:.2f} ms")
    print(f"Tiempo promedio de respuesta: {suma_respuesta / n:.2f} ms")
    print(f"Tiempo promedio en Cola de Listos: {suma_espera_listos / n:.2f} ms")
    print(f"Tiempo promedio esperando E/S: {suma_espera_io / n:.2f} ms")


def simular_fcfs(procesos: List[Proceso]) -> None:
    """
    Simula FCFS.

    Colas usadas:

    1. Cola de RAM:
       Contiene los procesos que ya llegaron al sistema y están cargados en RAM.
       Como el ejercicio no da capacidad de RAM, todos los procesos que llegan
       entran directamente a RAM.

    2. Cola de Procesos Listos:
       Contiene los procesos que están listos para usar CPU.

    3. Cola de Operaciones de Entrada/Salida:
       Contiene los procesos esperando para usar el dispositivo de E/S.

    Reglas FCFS:
    - El primer proceso que llega a la Cola de Listos usa primero el CPU.
    - El CPU no interrumpe una ráfaga de CPU.
    - Si un proceso debe hacer E/S, sale del CPU y pasa a la Cola de E/S.
    - Cuando termina su E/S, vuelve al final de la Cola de Listos.
    """

    procesos_por_llegar: Deque[Proceso] = deque(
        sorted(procesos, key=lambda p: (p.llegada, int(p.pid[1:])))
    )

    cola_ram: Deque[Proceso] = deque()
    cola_listos: Deque[Proceso] = deque()
    cola_io: Deque[Proceso] = deque()

    cpu_actual: Optional[Proceso] = None
    io_actual: Optional[Proceso] = None

    tiempo = 0
    finalizados = 0
    total_procesos = len(procesos)

    gantt_cpu: List[List] = []
    gantt_io: List[List] = []

    print("\n\n========== INICIO DE LA SIMULACIÓN FCFS ==========")

    while finalizados < total_procesos:

        print(f"\n========== TIEMPO {tiempo} ms ==========")

        # ----------------------------------------------------
        # 1. Llegan procesos al sistema
        # ----------------------------------------------------
        while procesos_por_llegar and procesos_por_llegar[0].llegada == tiempo:
            proceso = procesos_por_llegar.popleft()

            proceso.estado = "LISTO"

            cola_ram.append(proceso)
            cola_listos.append(proceso)

            print(f"Llega {proceso.pid} al sistema.")
            print(f"{proceso.pid} entra a la Cola de RAM.")
            print(f"{proceso.pid} entra a la Cola de Procesos Listos.")

        # ----------------------------------------------------
        # 2. Si el CPU está libre, toma el primero de listos
        # ----------------------------------------------------
        if cpu_actual is None and cola_listos:
            cpu_actual = cola_listos.popleft()
            cpu_actual.estado = "EJECUTANDO"

            tipo, duracion = cpu_actual.rafagas[cpu_actual.indice_rafaga]
            cpu_actual.restante = duracion

            if cpu_actual.inicio_primera_vez is None:
                cpu_actual.inicio_primera_vez = tiempo

            print(f"CPU toma a {cpu_actual.pid} por FCFS.")

        # ----------------------------------------------------
        # 3. Si el dispositivo de E/S está libre, toma el primero
        # ----------------------------------------------------
        if io_actual is None and cola_io:
            io_actual = cola_io.popleft()
            io_actual.estado = "E/S"

            tipo, duracion = io_actual.rafagas[io_actual.indice_rafaga]
            io_actual.restante = duracion

            print(f"Dispositivo de E/S toma a {io_actual.pid} por FCFS.")

        # ----------------------------------------------------
        # 4. Mostrar estado actual de las colas
        # ----------------------------------------------------
        print(mostrar_proceso_actual(cpu_actual, "CPU"))
        print(mostrar_proceso_actual(io_actual, "E/S"))

        print(f"Cola de RAM: {mostrar_cola_ram(cola_ram)}")
        print(f"Cola de Procesos Listos: {mostrar_cola_simple(cola_listos)}")
        print(f"Cola de Operaciones de E/S: {mostrar_cola_simple(cola_io)}")

        # ----------------------------------------------------
        # 5. Guardar Gantt
        # ----------------------------------------------------
        agregar_a_gantt(gantt_cpu, tiempo, cpu_actual.pid if cpu_actual else "IDLE")
        agregar_a_gantt(gantt_io, tiempo, io_actual.pid if io_actual else "IDLE")

        # ----------------------------------------------------
        # 6. Aumentar tiempos de espera
        # ----------------------------------------------------
        for p in cola_listos:
            p.espera_listos += 1

        for p in cola_io:
            p.espera_io += 1

        # ----------------------------------------------------
        # 7. Ejecutar 1 ms de CPU
        # ----------------------------------------------------
        if cpu_actual is not None:
            cpu_actual.restante -= 1

        # ----------------------------------------------------
        # 8. Ejecutar 1 ms de Entrada/Salida
        # ----------------------------------------------------
        if io_actual is not None:
            io_actual.restante -= 1

        # ----------------------------------------------------
        # 9. Avanzar el tiempo
        # ----------------------------------------------------
        tiempo += 1

        # ----------------------------------------------------
        # 10. Revisar si terminó la ráfaga de CPU
        # ----------------------------------------------------
        if cpu_actual is not None and cpu_actual.restante == 0:

            cpu_actual.indice_rafaga += 1

            # Si ya no tiene más ráfagas, el proceso termina
            if cpu_actual.indice_rafaga >= len(cpu_actual.rafagas):
                cpu_actual.fin = tiempo
                cpu_actual.estado = "FINALIZADO"

                quitar_de_ram(cola_ram, cpu_actual)

                print(f"{cpu_actual.pid} finalizó completamente en t={tiempo} ms.")
                print(f"{cpu_actual.pid} sale de la Cola de RAM.")

                finalizados += 1

            else:
                # Si todavía tiene ráfagas, la siguiente debe ser E/S
                tipo_siguiente, duracion_siguiente = cpu_actual.rafagas[cpu_actual.indice_rafaga]

                if tipo_siguiente == "ES":
                    cpu_actual.estado = "ESPERANDO_E/S"
                    cola_io.append(cpu_actual)

                    print(f"{cpu_actual.pid} terminó su ráfaga de CPU.")
                    print(f"{cpu_actual.pid} pasa a la Cola de Operaciones de E/S.")

            cpu_actual = None

        # ----------------------------------------------------
        # 11. Revisar si terminó la operación de E/S
        # ----------------------------------------------------
        if io_actual is not None and io_actual.restante == 0:

            io_actual.indice_rafaga += 1

            # Después de E/S debe volver a CPU si todavía tiene ráfagas
            if io_actual.indice_rafaga < len(io_actual.rafagas):
                io_actual.estado = "LISTO"
                cola_listos.append(io_actual)

                print(f"{io_actual.pid} terminó su operación de E/S en t={tiempo} ms.")
                print(f"{io_actual.pid} vuelve a la Cola de Procesos Listos.")

            else:
                # Este caso casi no se usa aquí, porque normalmente termina en CPU
                io_actual.fin = tiempo
                io_actual.estado = "FINALIZADO"

                quitar_de_ram(cola_ram, io_actual)

                print(f"{io_actual.pid} finalizó completamente en t={tiempo} ms.")
                print(f"{io_actual.pid} sale de la Cola de RAM.")

                finalizados += 1

            io_actual = None

    imprimir_gantt(gantt_cpu, "DIAGRAMA DE GANTT DEL CPU")
    imprimir_gantt(gantt_io, "DIAGRAMA DE GANTT DE ENTRADA/SALIDA")
    imprimir_resultados(procesos)


def main() -> None:
    procesos = pedir_procesos()
    simular_fcfs(procesos)


if __name__ == "__main__":
    main()