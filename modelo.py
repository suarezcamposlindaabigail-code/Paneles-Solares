from pulp import *

def resolver_paneles(area_techo=100, consumo_kwh=160, horas_sol=4.5):
    """
    Resuelve el modelo LP de minimización de costo de instalación de paneles solares.

    Paneles disponibles:
        Panel A: 1.9 m², 400W, $190
        Panel B: 2.1 m², 450W, $205
        Panel C: 2.5 m², 550W, $255

    Parámetros:
        area_techo  -- metros cuadrados disponibles en el techo
        consumo_kwh -- consumo mensual del hogar en KWH
        horas_sol   -- horas pico de sol por día (Valle Central CR)

    Retorna:
        x, y, z     -- cantidad óptima de paneles A, B, C
        costo_total -- inversión mínima en dólares
        generacion  -- energía generada mensualmente en KWH
        status      -- estado del solver
    """

    # Producción mensual por panel (KW * horas_sol * 30 días)
    prod_a = (0.400 * horas_sol * 30)   # KWH/mes panel A
    prod_b = (0.450 * horas_sol * 30)   # KWH/mes panel B
    prod_c = (0.550 * horas_sol * 30)   # KWH/mes panel C

    modelo = LpProblem("Paneles_Solares", LpMinimize)

    # Variables de decisión — enteras y no negativas
    x = LpVariable("Panel_A", lowBound=0, cat="Integer")
    y = LpVariable("Panel_B", lowBound=0, cat="Integer")
    z = LpVariable("Panel_C", lowBound=0, cat="Integer")

    # Función objetivo: Min W = 190X + 205Y + 255Z
    modelo += 190*x + 205*y + 255*z, "Costo_total"

    # R1 — Área del techo disponible (m²)
    modelo += 1.9*x + 2.1*y + 2.5*z <= area_techo, "Restriccion_area"

    # R2 — Consumo energético mínimo (KWH/mes)
    modelo += prod_a*x + prod_b*y + prod_c*z >= consumo_kwh, "Restriccion_energia"

    # R3 — No negatividad (implícita en lowBound=0)

    modelo.solve(PULP_CBC_CMD(msg=0))

    costo_total = value(modelo.objective)
    xa = x.varValue or 0
    ya = y.varValue or 0
    za = z.varValue or 0
    generacion = prod_a*xa + prod_b*ya + prod_c*za

    return xa, ya, za, costo_total, generacion, LpStatus[modelo.status]
