import streamlit as st
from modelo import resolver_paneles

# ── Configuración de página ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Optimización Paneles Solares",
    page_icon="☀️",
    layout="centered",
)

# ── Encabezado ─────────────────────────────────────────────────────────────────
st.title("☀️ Optimizador de Paneles Solares")
st.markdown(
    "**Modelo de Programación Lineal** — Minimización de inversión en instalación solar  \n"
    "Modelos de Optimización Industrial · UCR · I-2026"
)
st.divider()

# ── Descripción del modelo ─────────────────────────────────────────────────────
with st.expander("📐 Ver descripción del modelo LP"):
    st.markdown("""
**Función objetivo:**
$$W = 190X + 205Y + 255Z$$

**Restricciones:**
- $R_1$: $1.9X + 2.1Y + 2.5Z \\leq \\text{Área del techo (m}^2)$
- $R_2$: $54X + 60.75Y + 74.25Z \\geq \\text{Consumo (KWH/mes)}$  
  *(con 4.5 h de sol/día — Valle Central CR)*
- $R_3$: $X, Y, Z \\geq 0$ y enteras

| Panel | Área | Potencia | Costo |
|-------|------|----------|-------|
| A     | 1.9 m² | 400 W | \$190 |
| B     | 2.1 m² | 450 W | \$205 |
| C     | 2.5 m² | 550 W | \$255 |
""")

# ── Parámetros de entrada ──────────────────────────────────────────────────────
st.subheader("🏡 Parámetros del hogar")

col1, col2 = st.columns(2)

with col1:
    area_techo = st.slider(
        "Área disponible del techo (m²)",
        min_value=20,
        max_value=300,
        value=100,
        step=10,
        help="Metros cuadrados del techo donde se pueden instalar paneles"
    )
    consumo_kwh = st.slider(
        "Consumo energético mensual (KWH/mes)",
        min_value=50,
        max_value=500,
        value=160,
        step=10,
        help="Consumo mensual promedio del hogar en kilovatios-hora"
    )

with col2:
    horas_sol = st.slider(
        "Horas pico de sol por día",
        min_value=3.0,
        max_value=7.0,
        value=4.5,
        step=0.5,
        help="Horas pico solar diarias (Valle Central CR ≈ 4.5 h)"
    )

    # Casas predefinidas del documento
    st.markdown("**⚡ Cargar casa del estudio:**")
    col_a, col_b, col_c = st.columns(3)
    cargar_casa = None
    with col_a:
        if st.button("Casa 1\n100m²·160KWH"):
            cargar_casa = (100, 160)
    with col_b:
        if st.button("Casa 2\n120m²·160KWH"):
            cargar_casa = (120, 160)
    with col_c:
        if st.button("Casa 3\n160m²·230KWH"):
            cargar_casa = (160, 230)

# Si el usuario presionó un botón de casa predefinida, se muestran los valores
if cargar_casa:
    st.info(
        f"ℹ️  Usá los sliders para ajustar manualmente a: "
        f"Área = {cargar_casa[0]} m² · Consumo = {cargar_casa[1]} KWH/mes"
    )

st.divider()

# ── Botón de optimización ──────────────────────────────────────────────────────
if st.button("🔍 Optimizar", use_container_width=True, type="primary"):
    x, y, z, costo, generacion, status = resolver_paneles(
        area_techo=area_techo,
        consumo_kwh=consumo_kwh,
        horas_sol=horas_sol,
    )

    st.subheader("📊 Resultado de la optimización")

    if status == "Optimal":
        # Métricas principales
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Panel A (X*)", f"{int(x)} unid.")
        col2.metric("Panel B (Y*)", f"{int(y)} unid.")
        col3.metric("Panel C (Z*)", f"{int(z)} unid.")
        col4.metric("Costo mínimo (W*)", f"${costo:,.0f}")

        total_paneles = int(x + y + z)
        area_usada = 1.9*x + 2.1*y + 2.5*z

        st.divider()

        col5, col6, col7 = st.columns(3)
        col5.metric("Total de paneles", total_paneles)
        col6.metric("Área utilizada", f"{area_usada:.1f} m²")
        col7.metric("Energía generada", f"{generacion:.1f} KWH/mes")

        # Excedente de energía
        excedente = generacion - consumo_kwh
        if excedente >= 0:
            st.success(
                f"✅ El sistema cubre el consumo con un **excedente de {excedente:.1f} KWH/mes** "
                f"({excedente / consumo_kwh * 100:.1f}% adicional)."
            )
        else:
            st.error(
                f"⚠️ El sistema **no cubre** el consumo: faltan {abs(excedente):.1f} KWH/mes. "
                "Aumentá el área disponible o revisá los parámetros."
            )

        # Interpretación
        st.subheader("📝 Interpretación")
        st.markdown(f"""
La solución óptima para un hogar con **{area_techo} m²** de techo disponible y un consumo de 
**{consumo_kwh} KWH/mes** es instalar:

- **{int(x)} panel(es) tipo A** (400W, $190 c/u)
- **{int(y)} panel(es) tipo B** (450W, $205 c/u)  
- **{int(z)} panel(es) tipo C** (550W, $255 c/u)

Esta combinación representa la **inversión mínima de ${costo:,.0f}** que satisface 
la demanda energética del hogar, utilizando **{area_usada:.1f} m²** de los {area_techo} m² 
disponibles y generando **{generacion:.1f} KWH/mes**.
""")

        # Tabla de desglose de costos
        st.subheader("💰 Desglose de inversión")
        if any([x > 0, y > 0, z > 0]):
            data = []
            if x > 0:
                data.append({"Panel": "A", "Cantidad": int(x), "Costo unitario": "$190", "Subtotal": f"${190*x:,.0f}", "Área (m²)": f"{1.9*x:.1f}"})
            if y > 0:
                data.append({"Panel": "B", "Cantidad": int(y), "Costo unitario": "$205", "Subtotal": f"${205*y:,.0f}", "Área (m²)": f"{2.1*y:.1f}"})
            if z > 0:
                data.append({"Panel": "C", "Cantidad": int(z), "Costo unitario": "$255", "Subtotal": f"${255*z:,.0f}", "Área (m²)": f"{2.5*z:.1f}"})
            st.table(data)

    else:
        st.error(
            f"❌ El solver devolvió estado: **{status}**. "
            "Es posible que las restricciones no tengan solución factible con el área y consumo actuales. "
            "Intentá aumentar el área del techo."
        )

# ── Pie de página ──────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "Tarea 1 · Modelos de Optimización Industrial · UCR · I-2026  \n"
    "Melissa Mora Bolaños · Linda Suárez Campos"
)
