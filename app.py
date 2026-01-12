from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# =====================
# CARGAR DATOS
# =====================
df = pd.read_csv("becas_limpias_mexico.csv", encoding="utf-8")

# Normalizar columnas
df.columns = df.columns.str.lower()

# Fecha → año
df['fecha_alta'] = pd.to_datetime(df['fecha_alta'], errors='coerce')
df['anio'] = df['fecha_alta'].dt.year


@app.route("/")
def index():

    municipio = request.args.get("municipio")
    anio_sel = request.args.get("anio")

    df_filtrado = df.copy()

    if municipio:
        df_filtrado = df_filtrado[df_filtrado['nom_mun'] == municipio]

    if anio_sel:
        df_filtrado = df_filtrado[df_filtrado['anio'] == int(anio_sel)]

    # =====================
    # KPIs 🔥
    # =====================
    kpi_total = df_filtrado['beca'].sum()
    kpi_municipios = df_filtrado['nom_mun'].nunique()
    kpi_anios = df_filtrado['anio'].nunique()
    kpi_promedio = (
        df_filtrado
        .groupby('nom_mun')['beca']
        .sum()
        .mean()
    )

    # =====================
    # TABLA
    # =====================
    tabla = df_filtrado.head(1000).to_html(
        classes="table table-striped table-sm",
        index=False
    )

    # =====================
    # SELECTORES
    # =====================
    municipios = sorted(df['nom_mun'].dropna().unique().tolist())
    anios = sorted(df['anio'].dropna().unique().astype(int).tolist())

    # =====================
    # GRÁFICA MUNICIPIOS
    # =====================
    mun_group = (
        df_filtrado.groupby('nom_mun')['beca']
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    # =====================
    # GRÁFICA AÑOS
    # =====================
    anio_group = (
        df.groupby('anio')['beca']
        .sum()
        .sort_index()
    )

    # =====================
    # RENDER
    # =====================
    return render_template(
        "index.html",
        tabla=tabla,
        municipios=municipios,
        anios=anios,
        mun_labels=mun_group.index.tolist(),
        mun_values=mun_group.values.tolist(),
        anio_labels=anio_group.index.tolist(),
        anio_values=anio_group.values.tolist(),

        # KPIs 👇
        kpi_total=kpi_total,
        kpi_municipios=kpi_municipios,
        kpi_anios=kpi_anios,
        kpi_promedio=kpi_promedio
    )


if __name__ == "__main__":
    app.run(debug=True)

if __name__ == "__main__":
    app.run()
