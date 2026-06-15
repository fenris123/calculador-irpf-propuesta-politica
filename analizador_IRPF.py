# pip install pandas

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# PASO 0:  LEER LOS DATOS

# Ruta al archivo (independiente del directorio donde esté el proyecto)
fichero = Path(__file__).resolve().parent / "entrada" / "grafico1_data.csv"

# Lectura del CSV
df = (
    pd.read_csv(
        fichero,
        sep=";",
        header=None,
        names=[
            "Eliminar",
            "Salario",
            "Porcentaje de trabajadores"
        ]
    )
    .drop(columns="Eliminar")
)

TOTAL_TRABAJADORES =  int(21857900)   # FUENTE:  EPA CUARTO TRIMESTRE 2024)


# PASO 1:  Transformaciones del df

# Número de trabajadores en cada franja
df["Trabajadores"] = (
    df["Porcentaje de trabajadores"]
    / 100
    * TOTAL_TRABAJADORES
)

# Masa salarial de cada franja
df["Ingresos_franja"] = (
    df["Salario"]
    * df["Trabajadores"]
)


# PASO 2: CÁLCULO DE LA RECAUDACIÓN POR TRAMOS (PROPUESTA VOX)


def calcular_irpf_vox(salario):
    """Calcula la cuota de IRPF individual según la propuesta de VOX"""
    if salario <= 22000:
        return 0.0
    elif salario <= 70000:
        # Exento hasta 22k, el resto al 15%
        return (salario - 22000) * 0.15
    else:
        # Exento hasta 22k, tramo medio al 15% y el exceso al 25%
        tramo_medio = (70000 - 22000) * 0.15
        tramo_alto = (salario - 70000) * 0.25
        return tramo_medio + tramo_alto

# Calcular el impuesto por trabajador en cada fila
df["Impuesto_individual"] = df["Salario"].apply(calcular_irpf_vox)

# Calcular la recaudación total de esa franja de trabajadores
df["Recaudacion_franja"] = df["Impuesto_individual"] * df["Trabajadores"]

# Desglose de recaudación según la procedencia del dinero

df["Recaudacion_Tramo2"] = np.where(
    df["Salario"] > 70000,
    (70000 - 22000) * 0.15 * df["Trabajadores"],
    np.where(df["Salario"] > 22000, (df["Salario"] - 22000) * 0.15 * df["Trabajadores"], 0)
)

df["Recaudacion_Tramo3"] = np.where(
    df["Salario"] > 70000,
    (df["Salario"] - 70000) * 0.25 * df["Trabajadores"],
    0
)

# --- Totales agregados ---
recaudacion_total_tramo2 = df["Recaudacion_Tramo2"].sum()
recaudacion_total_tramo3 = df["Recaudacion_Tramo3"].sum()
recaudacion_total_vox = df["Recaudacion_franja"].sum()

# Mostrar resultados por pantalla
print("=== RESULTADOS ESTIMACIÓN RECAUDACIÓN IRPF (VOX) ===")
print(f"Recaudación total en el Tramo 2 (Tipo 15%): {recaudacion_total_tramo2 / 1e9:.3f} mil millones de €")
print(f"Recaudación total en el Tramo 3 (Tipo 25%): {recaudacion_total_tramo3 / 1e9:.3f} mil millones de €")
print(f"---------------------------------------------------")
print(f"RECAUDACIÓN ESTIMADA TOTAL:                 {recaudacion_total_vox / 1e9:.3f} mil millones de €")





# PASO 3: Gráfica con los tramos de vox
fig, ax = plt.subplots(figsize=(12, 6))

# Eje X e Y
x = df["Salario"]
y = df["Ingresos_franja"] / 1e9  # Miles de millones de €

# Máscaras de los tres tramos (fíjate en el uso de >= para que se solapen en las fronteras)
m1 = x <= 22000
m2 = (x >= 22000) & (x <= 70000)
m3 = x >= 70000

# --- COLORES DE FONDO (Rellenos) ---
# Tramo 1: 0 - 22.000 €
ax.fill_between(
    x[m1], y[m1],
    color="lightblue",
    alpha=0.5,
    label="Exento (<22k €)"
)

# Tramo 2: 22.000 - 70.000 €
ax.fill_between(
    x[m2], y[m2],
    color="cornflowerblue",
    alpha=0.5,
    label="Tramo 15% (22k - 70k €)"
)

# Tramo 3: Más de 70.000 €
ax.fill_between(
    x[m3], y[m3],
    color="steelblue",
    alpha=0.5,
    label="Tramo 25% (>70k €)"
)

# --- LÍNEA CONTINUA PRINCIPAL ---
# Dibujamos toda la línea de golpe para eliminar cualquier rotura o salto visual
ax.plot(
    x, y,
    color="navy",
    linewidth=2
)

# Líneas verticales de referencia (tramos)
ax.axvline(x=22000, color="grey", linestyle="--", linewidth=1.2)
ax.axvline(x=70000, color="grey", linestyle="--", linewidth=1.2)


# --- TEXTOS DENTRO DE LOS BLOQUES (RECAUDACIÓN) ---
# Estilo común para los cuadros de texto
estilo_caja = dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="none", alpha=0.8)
estilo_caja_total = dict(boxstyle="round,pad=0.5", facecolor="#FFF2CC", edgecolor="orange", alpha=0.9, linewidth=1.5)


# Altura de los textos (bajado al 30% del máximo)
altura_texto_bloques = y.max() * 0.3
altura_texto_total = y.max() * 0.98


# Texto Bloque 1 (Exento)
ax.text(
    x=11000, y=altura_texto_bloques,
    s="Recaudación:\n0.000 mil mill. €",
    color="darkblue", fontsize=10, fontweight="bold",
    ha="center", va="center", bbox=estilo_caja
)

# Texto Bloque 2 (Tramo 15%)
ax.text(
    x=46000, y=altura_texto_bloques,
    s=f"Recaudación:\n{recaudacion_total_tramo2 / 1e9:.3f} mil mill. €",
    color="darkblue", fontsize=10, fontweight="bold",
    ha="center", va="center", bbox=estilo_caja
)

# Texto Bloque 3 (Tramo 25%)
# Colocamos la X un poco más a la derecha de los 70k (ej. 85k o el punto medio disponible en el eje X)
x_centro_tramo3 = 70000 + (x.max() - 70000) / 2 if x.max() > 70000 else 85000
ax.text(
    x=x_centro_tramo3, y=altura_texto_bloques,
    s=f"Recaudación:\n{recaudacion_total_tramo3 / 1e9:.3f} mil mill. €",
    color="darkblue", fontsize=10, fontweight="bold",
    ha="center", va="center", bbox=estilo_caja
)


x_centro_grafica = x.min() + (x.max() - x.min()) / 2
ax.text(
    x=x_centro_grafica, y=altura_texto_total,
    s=f"RECAUDACIÓN ESTIMADA TOTAL: {recaudacion_total_vox / 1e9:.3f} MIL MILLONES DE €",
    color="black", fontsize=11, fontweight="bold",
    ha="center", va="center", bbox=estilo_caja_total
)



# Etiquetas y formato
ax.set_title("Distribución de la masa salarial por tramos de la propuesta de VOX", fontsize=14, fontweight='bold')
ax.set_xlabel("Salario anual (€)", fontsize=12)
ax.set_ylabel("Ingresos de la franja (miles de millones de €)", fontsize=12)
ax.legend(loc="upper right")


plt.tight_layout()
plt.show()







# PASO 4: CÁLCULO DE LA RECAUDACIÓN POR TRAMOS (IRPF ACTUAL NACIONAL)


def calcular_irpf_actual(salario):
    """Calcula la cuota de IRPF individual según la escala estatal actual"""
    impuesto = 0.0

    # Tramo 1: Hasta 12.450 € al 19%
    if salario <= 12450:
        return salario * 0.19
    else:
        impuesto += 12450 * 0.19

    # Tramo 2: De 12.450 a 20.199 € al 24%
    if salario <= 20199:
        return impuesto + (salario - 12450) * 0.24
    else:
        impuesto += (20199 - 12450) * 0.24

    # Tramo 3: De 20.200 a 35.199 € al 30%
    if salario <= 35199:
        return impuesto + (salario - 20199) * 0.30
    else:
        impuesto += (35199 - 20199) * 0.30

    # Tramo 4: De 35.200 a 59.999 € al 37%
    if salario <= 59999:
        return impuesto + (salario - 35199) * 0.37
    else:
        impuesto += (59999 - 35199) * 0.37

    # Tramo 5: De 60.000 a 299.999 € al 45%
    if salario <= 299999:
        return impuesto + (salario - 59999) * 0.45
    else:
        impuesto += (299999 - 59999) * 0.45
        # Tramo 6: A partir de 300.000 € al 47%
        return impuesto + (salario - 299999) * 0.47

# Calcular el impuesto por trabajador y la recaudación de la franja (Actual)
df["Impuesto_individual_actual"] = df["Salario"].apply(calcular_irpf_actual)
df["Recaudacion_franja_actual"] = df["Impuesto_individual_actual"] * df["Trabajadores"]

# Desglose de recaudación acumulada por tramos para el modelo actual
df["Rec_Actual_T1"] = np.where(df["Salario"] > 12450, 12450 * 0.19, df["Salario"] * 0.19) * df["Trabajadores"]

df["Rec_Actual_T2"] = np.where(
    df["Salario"] > 20199, (20199 - 12450) * 0.24,
    np.where(df["Salario"] > 12450, (df["Salario"] - 12450) * 0.24, 0)
) * df["Trabajadores"]

df["Rec_Actual_T3"] = np.where(
    df["Salario"] > 35199, (35199 - 20199) * 0.30,
    np.where(df["Salario"] > 20199, (df["Salario"] - 20199) * 0.30, 0)
) * df["Trabajadores"]

df["Rec_Actual_T4"] = np.where(
    df["Salario"] > 59999, (59999 - 35199) * 0.37,
    np.where(df["Salario"] > 35199, (df["Salario"] - 35199) * 0.37, 0)
) * df["Trabajadores"]

df["Rec_Actual_T5"] = np.where(
    df["Salario"] > 299999, (299999 - 59999) * 0.45,
    np.where(df["Salario"] > 59999, (df["Salario"] - 59999) * 0.45, 0)
) * df["Trabajadores"]

df["Rec_Actual_T6"] = np.where(df["Salario"] > 299999, (df["Salario"] - 299999) * 0.47, 0) * df["Trabajadores"]

# --- Totales agregados Actual ---
rec_act_t1 = df["Rec_Actual_T1"].sum()
rec_act_t2 = df["Rec_Actual_T2"].sum()
rec_act_t3 = df["Rec_Actual_T3"].sum()
rec_act_t4 = df["Rec_Actual_T4"].sum()
rec_act_t5 = df["Rec_Actual_T5"].sum()
rec_act_t6 = df["Rec_Actual_T6"].sum()
recaudacion_total_actual = df["Recaudacion_franja_actual"].sum()


# --- PRINT DE RESULTADOS COMPARATIVOS ---
print("=== RESULTADOS ESTIMACIÓN RECAUDACIÓN IRPF (VOX) ===")
print(f"Recaudación total en el Tramo 2 (Tipo 15%): {recaudacion_total_tramo2 / 1e9:.3f} mil millones de €")
print(f"Recaudación total en el Tramo 3 (Tipo 25%): {recaudacion_total_tramo3 / 1e9:.3f} mil millones de €")
print(f"---------------------------------------------------")
print(f"RECAUDACIÓN ESTIMADA TOTAL VOX:             {recaudacion_total_vox / 1e9:.3f} mil millones de €\n")

print("=== RESULTADOS ESTIMACIÓN RECAUDACIÓN IRPF ACTUAL (ESTATAL) ===")
print(f"Recaudación Tramo 1 (19%): {rec_act_t1 / 1e9:.3f} mil millones de €")
print(f"Recaudación Tramo 2 (24%): {rec_act_t2 / 1e9:.3f} mil millones de €")
print(f"Recaudación Tramo 3 (30%): {rec_act_t3 / 1e9:.3f} mil millones de €")
print(f"Recaudación Tramo 4 (37%): {rec_act_t4 / 1e9:.3f} mil millones de €")
print(f"Recaudación Tramo 5 (45%): {rec_act_t5 / 1e9:.3f} mil millones de €")
print(f"Recaudación Tramo 6 (47%): {rec_act_t6 / 1e9:.3f} mil millones de €")
print(f"---------------------------------------------------")
print(f"RECAUDACIÓN ACTUAL ESTIMADA TOTAL:          {recaudacion_total_actual / 1e9:.3f} mil millones de €\n")

print("=== BALANCE COMPARATIVO ===")
diferencia_ingresos = recaudacion_total_vox - recaudacion_total_actual
print(f"VARIACIÓN EN RECAUDACIÓN (VOX - ACTUAL):   {diferencia_ingresos / 1e9:.3f} mil millones de €")





# PASO 5: GRÁFICA CON LOS TRAMOS ACTUALES (ESCALA ESTATAL)

fig2, ax2 = plt.subplots(figsize=(12, 6))

# Máscaras de los seis tramos actuales
ma1 = x <= 12450
ma2 = (x >= 12450) & (x <= 20199)
ma3 = (x >= 20199) & (x <= 35199)
ma4 = (x >= 35199) & (x <= 59999)
ma5 = (x >= 59999) & (x <= 299999)
ma6 = x >= 299999

# Colores degradados en tonos rojizos para diferenciar del sistema VOX
colores_actual = ["#fee5d9", "#fcbba1", "#fc9272", "#fb6a4a", "#de2d26", "#a50f15"]

ax2.fill_between(x[ma1], y[ma1], color=colores_actual[0], alpha=0.6, label="Tramo 19% (<12.4k)")
ax2.fill_between(x[ma2], y[ma2], color=colores_actual[1], alpha=0.6, label="Tramo 24% (12.4k-20.2k)")
ax2.fill_between(x[ma3], y[ma3], color=colores_actual[2], alpha=0.6, label="Tramo 30% (20.2k-35.2k)")
ax2.fill_between(x[ma4], y[ma4], color=colores_actual[3], alpha=0.6, label="Tramo 37% (35.2k-60k)")
ax2.fill_between(x[ma5], y[ma5], color=colores_actual[4], alpha=0.6, label="Tramo 45% (60k-300k)")
ax2.fill_between(x[ma6], y[ma6], color=colores_actual[5], alpha=0.6, label="Tramo 47% (>300k)")

# Línea continua principal (Actual)
ax2.plot(x, y, color="#7f0000", linewidth=2)

# Líneas verticales de referencia para los cortes del modelo actual
cortes_actual = [12450, 20199, 35199, 59999, 299999]
for corte in cortes_actual:
    if corte < x.max():
        ax2.axvline(x=corte, color="grey", linestyle="--", linewidth=1.0, alpha=0.7)

# --- TEXTOS EN LA GRÁFICA ACTUAL ---
estilo_caja_total_actual = dict(boxstyle="round,pad=0.5", facecolor="#FCE4D6", edgecolor="red", alpha=0.9, linewidth=1.5)

# Caja Total Recaudación Actual
ax2.text(
    x=x_centro_grafica, y=altura_texto_total,
    s=f"RECAUDACIÓN ESTIMADA TOTAL ACTUAL: {recaudacion_total_actual / 1e9:.3f} MIL MILLONES DE €",
    color="black", fontsize=11, fontweight="bold",
    ha="center", va="center", bbox=estilo_caja_total_actual
)

# Textos individuales compactos de los tramos (para evitar solapamientos en tramos estrechos)
ax2.text(x=6225, y=altura_texto_bloques, s=f"{rec_act_t1/1e9:.1f}B", color="#7f0000", fontsize=9, fontweight="bold", ha="center", bbox=estilo_caja)
ax2.text(x=16324, y=altura_texto_bloques + y.max()*0.1, s=f"{rec_act_t2/1e9:.1f}B", color="#7f0000", fontsize=9, fontweight="bold", ha="center", bbox=estilo_caja)
ax2.text(x=27699, y=altura_texto_bloques, s=f"{rec_act_t3/1e9:.1f}B", color="#7f0000", fontsize=9, fontweight="bold", ha="center", bbox=estilo_caja)
ax2.text(x=47599, y=altura_texto_bloques + y.max()*0.1, s=f"{rec_act_t4/1e9:.1f}B", color="#7f0000", fontsize=9, fontweight="bold", ha="center", bbox=estilo_caja)

x_centro_t5 = 60000 + (x.max() - 60000)/2 if x.max() < 299999 else 180000
ax2.text(x=x_centro_t5, y=altura_texto_bloques, s=f"{rec_act_t5/1e9:.1f}B", color="#7f0000", fontsize=9, fontweight="bold", ha="center", bbox=estilo_caja)

# Configuración formal de la gráfica actual
ax2.set_title("Distribución de la masa salarial por tramos del IRPF Actual (Nacional)", fontsize=14, fontweight='bold')
ax2.set_xlabel("Salario anual (€)", fontsize=12)
ax2.set_ylabel("Ingresos de la franja (miles de millones de €)", fontsize=12)
ax2.legend(loc="upper right", fontsize=9)
ax2.grid(alpha=0.3)

plt.tight_layout()
plt.show()

