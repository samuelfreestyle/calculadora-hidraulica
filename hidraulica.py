import math


def velocidad_flujo(caudal: float, diametro: float) -> float:
    """Calcula la velocidad media (m/s) a partir de caudal (m3/s) y diámetro (m)."""
    if diametro <= 0:
        raise ValueError("El diámetro debe ser mayor que cero.")
    area = math.pi * (diametro ** 2) / 4.0
    return caudal / area


def numero_reynolds(velocidad: float, diametro: float, densidad: float, viscosidad: float) -> float:
    """Calcula el número de Reynolds adimensional."""
    if viscosidad <= 0:
        raise ValueError("La viscosidad dinámica debe ser mayor que cero.")
    return (velocidad * diametro * densidad) / viscosidad


def regimen_flujo(reynolds: float) -> str:
    """Clasifica el régimen de flujo según el número de Reynolds."""
    if reynolds <= 2000.0:
        return "Laminar"
    elif reynolds < 4000.0:
        return "Transición"
    return "Turbulento"


def factor_friccion(
    reynolds: float,
    diametro: float,
    rugosidad: float,
    tol: float = 1e-8,
    max_iter: int = 200,
) -> tuple[float, int]:
    """
    Calcula el factor de fricción de Darcy-Weisbach.
    - Laminar (Re <= 2000): f = 64 / Re
    - Transición / Turbulento: inicializa con Swamee-Jain e itera Colebrook-White.
    """
    if reynolds <= 0:
        raise ValueError("El número de Reynolds debe ser mayor que cero.")

    if reynolds <= 2000.0:
        return 64.0 / reynolds, 0

    termino_rug = rugosidad / (3.7 * diametro)
    termino_re = 5.74 / (reynolds ** 0.9)
    f = 0.25 / ((math.log10(termino_rug + termino_re)) ** 2)

    for iteracion in range(1, max_iter + 1):
        inv_sqrt_f = -2.0 * math.log10((rugosidad / (3.7 * diametro)) + (2.51 / (reynolds * math.sqrt(f))))
        f_nuevo = 1.0 / (inv_sqrt_f ** 2)
        if abs(f_nuevo - f) < tol:
            return f_nuevo, iteracion
        f = f_nuevo

    return f, max_iter


def perdida_carga_hf(
    f: float, longitud: float, diametro: float, velocidad: float, gravedad: float = 9.81
) -> float:
    """Calcula la pérdida de carga por fricción Hf (m) mediante Darcy-Weisbach."""
    return f * (longitud / diametro) * ((velocidad ** 2) / (2.0 * gravedad))


def calcular_tramo(
    caudal: float,
    diametro: float,
    longitud: float,
    rugosidad: float,
    densidad: float = 998.2,
    viscosidad: float = 1.002e-3,
    gravedad: float = 9.81,
) -> dict:
    """Ejecuta el cálculo hidráulico completo para un tramo de tubería."""
    velocidad = velocidad_flujo(caudal, diametro)
    reynolds = numero_reynolds(velocidad, diametro, densidad, viscosidad)
    regimen = regimen_flujo(reynolds)
    f, iteraciones = factor_friccion(reynolds, diametro, rugosidad)
    hf = perdida_carga_hf(f, longitud, diametro, velocidad, gravedad)

    return {
        "velocidad_m_s": velocidad,
        "reynolds": reynolds,
        "regimen": regimen,
        "factor_friccion_f": f,
        "iteraciones": iteraciones,
        "perdida_carga_hf_m": hf,
    }
def calcular_varios_tramos(tramos: list[dict]) -> list[dict]:
    """
    Calcula una lista de tramos de tubería.
    Cada elemento de `tramos` debe ser un diccionario con al menos:
    - 'caudal' (m3/s)
    - 'diametro' (m)
    - 'longitud' (m)
    - 'rugosidad' (m)
    Opcionales: 'nombre', 'densidad', 'viscosidad', 'gravedad'.
    """
    resultados = []
    for i, tramo in enumerate(tramos, start=1):
        datos = calcular_tramo(
            caudal=tramo["caudal"],
            diametro=tramo["diametro"],
            longitud=tramo["longitud"],
            rugosidad=tramo["rugosidad"],
            densidad=tramo.get("densidad", 998.2),
            viscosidad=tramo.get("viscosidad", 1.002e-3),
            gravedad=tramo.get("gravedad", 9.81),
        )
        datos["tramo"] = tramo.get("nombre", f"Tramo {i}")
        datos["longitud_m"] = tramo["longitud"]
        resultados.append(datos)
    return resultados
import csv


def exportar_resultados_csv(resultados: list[dict], ruta_archivo: str = "resultados_tramos.csv") -> str:
    """Exporta la lista de resultados de tramos a un archivo CSV."""
    if not resultados:
        raise ValueError("No hay resultados para exportar.")

    columnas = [
        "tramo",
        "longitud_m",
        "velocidad_m_s",
        "reynolds",
        "regimen",
        "factor_friccion_f",
        "iteraciones",
        "perdida_carga_hf_m",
    ]
    with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(resultados)

    return ruta_archivo
from openpyxl import Workbook
def exportar_resultados_excel(
    resultados: list[dict],
    ruta_archivo: str = "resultados_tramos.xlsx",
) -> str:
    """Exporta la lista de resultados de tramos a un archivo Excel (.xlsx)."""
    if not resultados:
        raise ValueError("No hay resultados para exportar.")

    wb = Workbook()
    ws = wb.active
    ws.title = "Calculo Hidraulico"

    columnas = [
        ("Tramo", "tramo"),
        ("Longitud (m)", "longitud_m"),
        ("Velocidad (m/s)", "velocidad_m_s"),
        ("Numero de Reynolds", "reynolds"),
        ("Regimen", "regimen"),
        ("Factor friccion f", "factor_friccion_f"),
        ("Iteraciones", "iteraciones"),
        ("Perdida Hf (m)", "perdida_carga_hf_m"),
    ]

    ws.append([encabezado for encabezado, _ in columnas])

    for r in resultados:
        ws.append([r.get(clave, "") for _, clave in columnas])

    fila_total = len(resultados) + 2
    ws.cell(row=fila_total, column=1, value="TOTAL ACUMULADO")
    ws.cell(row=fila_total, column=2, value=f"=SUM(B2:B{fila_total - 1})")
    ws.cell(row=fila_total, column=8, value=f"=SUM(H2:H{fila_total - 1})")

    wb.save(ruta_archivo)
    return ruta_archivo