# app.py

import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import matplotlib.patches as patches

# --- Configuración de la Página ---
# Esto debe ser lo primero que se ejecuta en tu script
st.set_page_config(
    page_title="Dashboard de Eficiencia Vehicular",
    page_icon="🚗",
    layout="wide"
)

# --- Título Principal ---
st.title("Dashboard de Eficiencia Vehicular")

# --- Barra Lateral con los Controles Interactivos ---
# En Streamlit, los controles suelen ir en una barra lateral (sidebar)
st.sidebar.header("Parámetros del Viaje")

# --- Controles de Streamlit ---
# En lugar de ipywidgets, usamos los componentes de Streamlit (st.slider, st.selectbox)

# Precios
st.sidebar.subheader("Precios por Unidad")
tarifa_electrica = st.sidebar.slider('Tarifa Eléctrica (S/kWh)', 0.5, 1.5, 0.709, 0.001, format='S/ %.3f')
precio_gnv = st.sidebar.slider('Precio GNV (S/m³)', 1.0, 3.0, 1.680, 0.05, format='S/ %.2f')
precio_glp = st.sidebar.slider('Precio GLP (S/galón)', 5.0, 12.0, 7.50, 0.10, format='S/ %.2f')
precio_gasolina = st.sidebar.slider('Precio Gasolina (S/galón)', 12.0, 25.0, 17.00, 0.10, format='S/ %.2f')

# Rendimientos
st.sidebar.subheader("Rendimiento por Tecnología")
rendimiento_bev = st.sidebar.slider('Rend. BEV (kWh/100km)', 10.0, 25.0, 16.0, 0.5)
rendimiento_gnv = st.sidebar.slider('Rend. GNV (km/m³)', 8.0, 25.0, 12.5, 0.5)
rendimiento_glp = st.sidebar.slider('Rend. GLP (km/galón)', 20.0, 50.0, 35.0, 1.0)
rendimiento_gasol = st.sidebar.slider('Rend. Gasolina (km/galón)', 25.0, 60.0, 40.0, 1.0)

st.sidebar.divider() # Un separador visual

# Controles resaltados
km_recorridos = st.sidebar.slider('Distancia del Viaje (km)', 50, 1000, 350, 10)
base_comparacion = st.sidebar.selectbox(
    'Base de Comparación:',
    ('Gasolina', 'GLP', 'GNV', 'BEV')
)

# --- Lógica y Cálculos (Esta parte es casi idéntica a tu código original) ---
costos = {
    'BEV': km_recorridos * (rendimiento_bev / 100) * tarifa_electrica,
    'GNV': km_recorridos * (1 / rendimiento_gnv) * precio_gnv,
    'GLP': km_recorridos * (1 / rendimiento_glp) * precio_glp,
    'Gasolina': km_recorridos * (1 / rendimiento_gasol) * precio_gasolina
}
colors_pro = {'BEV':'#0077b6', 'GNV':'#00b4d8', 'GLP':'#fca311', 'Gasolina':'#e74c3c'}

# --- Visualizaciones en la Página Principal ---

# Dividimos la página en dos columnas para los gráficos principales
col1, col2 = st.columns([1, 1.2]) # La segunda columna es un poco más ancha

# --- GRÁFICO PRINCIPAL: Costo Total del Viaje ---
with col1:
    st.subheader(f'Ranking de Costo para {km_recorridos} km')
    fig1, ax1 = plt.subplots(figsize=(6, 4)) # Tamaño ajustado
    
    sorted_costos = sorted(costos.items(), key=lambda item: item[1])
    labels_main = [c[0] for c in sorted_costos]
    costs_total_main = [c[1] for c in sorted_costos]
    bar_colors = [colors_pro[label] for label in labels_main]

    bars1 = ax1.barh(labels_main, costs_total_main, color=bar_colors, alpha=0.9)
    ax1.set_xlabel('Costo Total (Soles)', fontsize=10)
    ax1.spines['top'].set_visible(False); ax1.spines['right'].set_visible(False)
    ax1.tick_params(axis='x', labelsize=8)

    for bar in bars1:
        xval = bar.get_width()
        ax1.text(xval + (max(costs_total_main)*0.015), bar.get_y() + bar.get_height()/2, f'S/ {xval:.2f}', va='center', fontsize=9, fontweight='bold')
    
    st.pyplot(fig1) # Comando para mostrar el gráfico en Streamlit

# --- GRÁFICO PROFESIONAL: Panel de Control de Rendimiento ---
with col2:
    st.subheader('Panel de Control por Tecnología')
    fig2, axs = plt.subplots(1, 4, figsize=(8, 4)) # Tamaño ajustado
    
    costo_base_ref = costos[base_comparacion]
    tecnologias = {'BEV': (rendimiento_bev/100)*tarifa_electrica, 'GNV':(1/rendimiento_gnv)*precio_gnv, 'GLP':(1/rendimiento_glp)*precio_glp, 'Gasolina':(1/rendimiento_gasol)*precio_gasolina}
    costo_100km_max = max(costo * 100 for costo in tecnologias.values())

    for ax, (tech, costo_km) in zip(axs, tecnologias.items()):
        costo_100km = costo_km * 100
        ahorro_vs_base = (costos[base_comparacion] - costos[tech]) / costos[base_comparacion] if tech != base_comparacion else 0
        norm_cost = costo_100km / costo_100km_max
        color_indicador = plt.cm.RdYlGn_r(norm_cost)

        ax.set_xticks([]); ax.set_yticks([])
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
        
        ax.add_patch(patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.1", facecolor='#f0f0f0', edgecolor='none', transform=ax.transAxes, zorder=-1))
        
        ax.text(0.5, 0.88, tech, ha='center', va='center', fontsize=12, fontweight='bold', color=colors_pro[tech])
        ax.text(0.5, 0.65, f'S/ {costos[tech]:.2f}', ha='center', va='center', fontsize=13, fontweight='bold')
        ax.text(0.5, 0.55, f'Costo ({km_recorridos} km)', ha='center', va='center', fontsize=7, color='grey')
        ax.text(0.5, 0.38, f'S/ {costo_100km:.2f}', ha='center', va='center', fontsize=10, fontweight='bold')
        ax.text(0.5, 0.30, 'Costo / 100 km', ha='center', va='center', fontsize=7, color='grey')
        ahorro_color = '#2ecc71' if ahorro_vs_base > 0 else ('#e74c3c' if ahorro_vs_base < 0 else 'black')
        ax.text(0.5, 0.15, f'{ahorro_vs_base:.0%}', ha='center', va='center', fontsize=10, fontweight='bold', color=ahorro_color)
        ax.text(0.5, 0.08, f'Ahorro vs {base_comparacion}', ha='center', va='center', fontsize=7, color='grey')
        ax.add_patch(patches.Circle((0.15, 0.88), 0.07, facecolor=color_indicador, transform=ax.transAxes))

    st.pyplot(fig2)

st.divider()

# --- TABLA DE AHORROS ---
st.subheader('Matriz de Ahorro: Fila vs. Columna (%)')
df_table = pd.DataFrame(index=costos.keys(), columns=costos.keys(), dtype=float)
for row_tech in costos:
    for col_tech in costos:
        if row_tech != col_tech:
            ahorro = (costos[col_tech] - costos[row_tech]) / costos[col_tech]
            df_table.loc[row_tech, col_tech] = ahorro

st.dataframe(df_table.style.format("{:.0%}", na_rep='-').background_gradient(cmap='RdYlGn', axis=None, vmin=-1, vmax=1), use_container_width=True)