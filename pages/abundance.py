
#/pages/abundance.py


import src
import dash
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dash import html, dcc, callback, Input, Output


dash.register_page(__name__, name="Abundance", order=4)

FONT_SIZE = 12

# Lista ordenada de todos os clusters únicos disponíveis no DataFrame
clusters_list = src.loaders.load_cluster_list()

metallicity_options = {
    "Marino et al. 2013 (O3N2)": "marino13_o3n2",
    "Marino et al. 2013 (N2)": "marino13_n2",
    "Pettini & Pagel 2004 (O3N2)": "pp04",
    "Pettini & Pagel 2004 (N2)": "pp04_n2",
    "Curti et al 2020 (N2)": "curti20_n2",
    "Curti et al 2020 (O3N2)": "curti20_o3n2",
}
reverse_metallicity = {v: k for k, v in metallicity_options.items()}

layout = html.Div([
    # =====================================================================
    # SECTION: VISÃO GERAL (MÚLTIPLOS CLUSTERS)
    # =====================================================================

    html.Div([
        html.H3("Oxygen Abundance", style={"color": "#2a3f5f"}),

        html.P(
            'Explore gas-phase metallicity and its dependence on galaxy properties and environment.',
            className = 'section-description'
        ),
        
        html.Div(
            [
            html.Div(
                [
                html.Label(
                    "Select the Clusters:",
                    className = 'sub-section-title-clusters',
                ),
                dcc.Dropdown(
                    id="dropdown-cluster",
                    options=[{"label": c, "value": c} for c in clusters_list],
                    value=clusters_list[0]  if clusters_list else None,
                    multi=False, 
                    placeholder="Select one cluster...",
                    clearable=False
                ),  
                ], style={"flex": "1", "minWidth": "250px", "maxWidth": "400px"}),

            html.Div([
                html.Label
                (
                    "Select the calibrators:",
                    className = 'sub-section-title-calibrators',
                ),
                dcc.Dropdown(
                    id="dropdown-metallicity",
                    options=[{"label": k, "value": v} for k, v in metallicity_options.items()],
                    # Inicia selecionando apenas os 3 primeiros clusters (para não poluir a tela)
                    value=["marino13_o3n2"],
                    multi=False,  # Permite selecionar mais de um cluster
                    placeholder="Select one or more calibrators...",
                    style={"width": "100%", "maxWidth": "600px"},
                    clearable=False
                ),
            ], style={"flex": "1", "minWidth": "300px", "maxWidth": "500px"}),

            html.Div([
                html.Label(
                        "Mass Bin Width [M☉]:",
                        style={"fontWeight": "bold", "marginBottom": "8px", "display": "block"}
                    ),
                    dcc.RadioItems(
                        id="radio-mass-bin",
                        options=[
                            {"label": " 0.3", "value": 0.3},
                            {"label": " 0.5", "value": 0.5},
                            {"label": " 1.0", "value": 1.0},
                        ],
                        value=0.5,
                        inline=True,
                        inputStyle={"marginRight": "5px", "marginLeft": "12px"}
                    ),
            ], style={"minWidth": "220px"}),
        ], style={
            "display": "flex",
            "gap": "20px",
            "flexWrap": "wrap",
            "alignItems": "flex-start",
            "marginBottom": "20px"
        }),


        # =====================================================================
        # LINHA 1: MZR e SFR vs Abundância (Cluster Selecionado)
        # =====================================================================
        html.Div(
            [
                dcc.Graph(
                    id="mzr-graph",
                    mathjax=True,
                    style={"width": "580px", "height": "580px"}
                ),
                dcc.Graph(
                    id="sfr-z-graph",
                    mathjax=True,
                    style={"width": "580px", "height": "580px"}
                ),

                # dcc.Graph(
                #     id="r200-all-bins-graph",
                #     mathjax=True,
                #     style={"width": "580px", "height": "580px"}
                # ),

                # dcc.Graph(
                #     id="r200-cluster-bins-graph",
                #     mathjax=True,
                #     style={"width": "580px", "height": "580px"}
                # ),            
                
            ],
            style={
                "display": "flex",
                "gap": "20px",
                "flexWrap": "wrap",
                "alignItems": "flex-start",
                "marginTop": "10px"
            }
        ),
    ], style={"marginBottom": "20px"})
])


@callback(
    Output("mzr-graph", "figure"),
    Output("sfr-z-graph", "figure"),
    #Output("r200-all-bins-graph", "figure"),
    #Output("r200-cluster-bins-graph", "figure"),
    Input("dropdown-cluster", "value"),
    Input("dropdown-metallicity", "value"),
)
def update_mzr(selected_cluster, calibrators):
    # Caso o usuário limpe todos os filtros, evita erro criando um DataFrame vazio
    
    cluster_to_load = selected_cluster if selected_cluster else clusters_list[0]
    df2 = src.loaders.load_positions_filtered(cluster_to_load)
    df = src.loaders.load_positions()


    # Garante que calibrators seja sempre uma lista não vazia
    if not calibrators:
        calibrators = ["marino13_o3n2"]
    # elif isinstance(calibrators, str):
    #     calibrators = [calibrators]

    # =========================================================================
    # 1. GRÁFICO MZR (Massa Estelar vs Metalicidade)
    # =========================================================================
    fig_mzr = px.scatter(
        df2,
        x="taylor_mass",
        y=calibrators,
        color="sfr",
        color_continuous_scale=px.colors.sequential.Magenta,
        hover_data=["spec_key", "cluster"],
        labels={"value": "12 + log(O/H)", "variable": "Calibrator"},        
    )
    fig_mzr.for_each_trace(
        lambda t: t.update(name=reverse_metallicity.get(t.name, t.name))
    )

    # =========================================================================
    # 2. GRÁFICO SFR (Taxa de Formação Estelar vs Metalicidade)
    # =========================================================================
    fig_sfr = px.scatter(
        df2,
        x="sfr",
        y=calibrators,
        color="taylor_mass",
        color_continuous_scale=px.colors.sequential.Darkmint,
        hover_data=["spec_key", "cluster"],
        labels={"value": "12 + log(O/H)", "variable": "Calibrator"},        
    )    
    
    
    # Adiciona as curvas teóricas apenas no gráfico de Massa
    logM = np.linspace(8.5, 11.5, 200)
    logOH = -1.492 + 1.847 * logM - 0.08026 * logM**2  # Tremonti+04

    a, b, c = 8.53, 0.003, 4
    sanchezMstel = logM - 8
    sanchezOH = a + b * (sanchezMstel - c) * np.exp(-(sanchezMstel - c))

    fig_mzr.add_trace(
        go.Scatter(
            x=logM, y=logOH,
            mode="lines",
            line=dict(color="black", width=1.5, dash="dash"),
            name="Tremonti+04"
        )
    )
    fig_mzr.add_trace(
        go.Scatter(
            x=logM, y=sanchezOH,
            mode="lines",
            line=dict(color="black", width=1.5),
            name="Curti+20"
        )
    )

    # =========================================================================
    # ESTILIZAÇÃO (Aplicar estilo base ANTES dos ajustes de layout)
    # =========================================================================
    colorbar_style = dict(
        title=dict(
            font=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
            side="right"
        ),
        tickfont=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
        thickness=20,
        len=0.85,
        x=1.02
    )

    fig_mzr.update_layout(
        xaxis_title=r"log M⋆ [M☉]",
        yaxis_title="12 + log(O/H)",
        yaxis_range=[7.5, 9],
        xaxis_range=[5.5, 11],
        title=dict(
            text=f"Mass-Metallicity — {cluster_to_load}",
            x=0.5,
            xanchor="center",
            font=dict(size=FONT_SIZE, color="#2a3f5f")
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=11)
        ),
        margin=dict(l=60, r=20, t=60, b=130),
        coloraxis_colorbar=dict(**colorbar_style, title_text="log SFR [M☉/yr]")
    )

    fig_sfr.update_layout(
        yaxis_title="12 + log(O/H)",
        xaxis_title=r"log SFR [M☉/yr]",
        yaxis_range=[7.5, 9],
        title=dict(
            text=f"SFR-Metallicity — {cluster_to_load}",
            x=0.5,
            xanchor="center",
            font=dict(size=FONT_SIZE, color="#2a3f5f")
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=11)
        ),
        margin=dict(l=60, r=20, t=60, b=130),
        coloraxis_colorbar=dict(**colorbar_style, title_text="log Mstel [Msol]")
    )
    fig_sfr = src.utils.style_figure(fig_sfr)
    fig_mzr = src.utils.style_figure(fig_mzr)

    return fig_mzr, fig_sfr



#@callback(
#    Output("r200-all-bins-graph", "figure"),
#    Output("r200-cluster-bins-graph", "figure"),
#    Input("dropdown-cluster", "value"),
#    Input("dropdown-metallicity", "value"),
#    Input("radio-mass-bin", "value"),
#)
#def update_distance(selected_cluster, calibrators, bin_step):
#    cluster_to_load = selected_cluster if selected_cluster else clusters_list
#
#    if not calibrators:
#        calibrators = "marino13_o3n2"
#
#    # Carrega amostra do cluster selecionado e amostra inteira
#    df_cluster = src.utils.add_mass_bins(src.loaders.load_positions_filtered(cluster_to_load), bin_step)
#    df_all = src.utils.add_mass_bins(src.loaders.load_all_clusters(clusters_list), bin_step)






