
import dash
import plotly.graph_objects as go
from dash import html, dcc, callback, Input, Output, State
from src import loaders, utils
import plotly.express as px
import src


dash.register_page(__name__, name="Spectral Explorer", order=2)

# Lista ordenada de todos os clusters únicos disponíveis no DataFrame
clusters_list = loaders.load_cluster_list()


layout = html.Div([

    html.H2("Spectral Explorer", style={"fontFamily": "Helvetica, DejaVu Sans, Arial, sans-serif"}),

    # Painel de entrada flexível de RA e Dec
    html.Div([
        html.Div([
            html.Label("RA (deg ou HMS):", style={"fontWeight": "bold", "display": "block"}),
            dcc.Input(
                id="input-ra",
                type="text",  # Aceita tanto "202.4695" quanto "13:29:52.7" ou "13h29m52.7s"
                placeholder="Ex: 202.4695 or 13:29:52.7 or 13h29m52.7s",
                style={"padding": "8px", "width": "230px", "fontSize": "16px"}
            ),
        ]),

        html.Div([
            html.Label("Dec (deg ou DMS):", style={"fontWeight": "bold", "display": "block"}),
            dcc.Input(
                id="input-dec",
                type="text",  # Aceita tanto "47.1952" quanto "+47:11:43" ou "+47d11m43s"
                placeholder="Ex: 47.1952 or +47:11:43 or +47d11m43s",
                style={"padding": "8px", "width": "230px", "fontSize": "16px"}
            ),
        ]),

        html.Button(
            "Search spectra",
            id="btn-buscar-espectro",
            n_clicks=0,
            style={
                "padding": "10px 20px",
                "fontSize": "16px",
                "backgroundColor": "#a53095",
                "color": "white",
                "border": "none",
                "borderRadius": "4px",
                "cursor": "pointer",
                "alignSelf": "flex-end"
            }
        ),
    ], style={"display": "flex", "gap": "15px", "flexWrap": "wrap", "marginBottom": "15px"}),

    # Seletor de componentes
    html.Div([
        html.Label("Select the components:", style={"fontWeight": "bold", "marginRight": "15px"}),
        dcc.Checklist(
            id="checklist-componentes",
            options=[
                {"label": " Observed spectra", "value": "observed"},
                {"label": " Stellar component", "value": "stellar"},
                #{"label": " Gas", "value": "gas"},
                #{"label": " Continuum", "value": "continuum"},
                {"label": " Emission-line model", "value": "model"},
            ],
            value=["observed"],
            inline=True,
            style={"display": "flex", "gap": "20px", "fontSize": "16px"}
        )
    ], style={"padding": "12px", "backgroundColor": "#f8f9fa", "borderRadius": "5px", "marginBottom": "15px"}),

    html.Div(id="info-galaxia-espectro", style={"marginBottom": "15px", "fontSize": "16px"}),

    dcc.Loading(
        type="circle",
        children=dcc.Graph(id="grafico-espectro", style={"height": "68vh"}, mathjax=True)
    )

    #html.Div([
    #    html.Label(
    #        "Select the Cluster:",
    #        style={"fontWeight": "bold", "marginBottom": "5px", "display": "block"}
    #    ),
    #    dcc.Dropdown(
    #        id="cluster",
    #        options=[{"label": c, "value": c} for c in clusters_list],
    #        # Inicia selecionando apenas os 3 primeiros clusters (para não poluir a tela)
    #        value=clusters_list[:1],
    #        multi=False,
    #        placeholder="Select one cluster...",
#
    #    ),
    #    # O dcc.Loading mostra um ícone de carregamento enquanto o Parquet é lido
    #    dcc.Loading(
    #        type="circle",
    #        children=dcc.Graph(
    #            id="graph-spectra",
    #            style={"height": "75vh"}
    #        )
    #    )
    #])
])

@callback(
    Output("grafico-espectro", "figure"),
    Output("info-galaxia-espectro", "children"),
    Input("btn-buscar-espectro", "n_clicks"),
    Input("checklist-componentes", "value"),
    State("input-ra", "value"),
    State("input-dec", "value"),
    prevent_initial_call=True
)

def atualizar_espectro(n_clicks, componentes_ativos, ra_input, dec_input, raio_arcsec=1):
    fig = go.Figure()

    if not ra_input or not dec_input:
        return fig, html.Span("Please, enter RA and Dec.", style={"color": "red"})

    # Converte qualquer formato digitado para graus decimais (deg)
    try:
        ra_deg, dec_deg = utils.parse_coordinates_to_deg(ra_input, dec_input)
    except Exception:
        return fig, html.Span(
            "Invalid RA or Dec. Try decimal or sexagesimal.",
            style={"color": "#b00020", "fontWeight": "bold"}
        )

    galaxia, sep_arcsec = loaders.load_nearest_galaxy(ra_deg, dec_deg, radius_arcsec=raio_arcsec)

    if galaxia is None or sep_arcsec > (raio_arcsec):
        return fig, html.Span(
            f"None galaxy found within {raio_arcsec} arcsec for (RA={ra_deg:.5f}°, Dec={dec_deg:.5f}°).",
            style={"color": "#b00020", "fontWeight": "bold"}
        )

    wave = galaxia["wave"]

    if "observed" in componentes_ativos:
        fig.add_trace(go.Scatter(x=wave, y=galaxia["observed"], mode="lines", line=dict(color="black", width=1.2), name="Observed spectra"))
    if "stellar" in componentes_ativos:
        fig.add_trace(go.Scatter(x=wave, y=galaxia["stellar"], mode="lines", line=dict(color="#1f77b4", width=1.8), name="Stellar component"))
    if "gas" in componentes_ativos:
        fig.add_trace(go.Scatter(x=wave, y=(galaxia["observed"] - galaxia["stellar"]), mode="lines", line=dict(color="#1f77b4", width=1.5), name="Gas component"))
    if "model" in componentes_ativos:
        fig.add_trace(go.Scatter(x=wave, y=galaxia["model"], mode="lines", line=dict(color="#d62728", width=1.8), name="Emission-line model"))
    #if "continuum" in componentes_ativos:
    #    fig.add_trace(go.Scatter(x=wave, y=galaxia["continuum"], mode="lines", line=dict(color="#d62728", width=1.8), name="Modelo Total"))

    fig.update_layout(
        #title=f"Cluster: {galaxia['cluster']} \n Galaxy_id: {galaxia['spec_key']} ",
        xaxis_title=r"Wavelength (Å)",
        yaxis_title=r"Flux (10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹)",
        hovermode="x unified"
    )
    #apply_scale_style(fig)
    fig = src.utils.style_figure(fig)

    info = html.Div([
        html.Div([
            html.Strong("Target (deg): "), f"RA = {ra_deg:.6f}°, Dec = {dec_deg:.6f}°"
        ], style={"marginBottom": "4px", "color": "#555", "fontSize": "14px"}),
        html.Div([
            html.Strong("RA: "), f"{galaxia['ra']:.6f}° |  ",
            html.Strong("Dec: "), f"{galaxia['dec']:.6f}° |  ",            
            html.Strong("z: "), f"{galaxia['redshift']:.4f} |  ",
            html.Strong("Cluster: "), f"{galaxia['cluster']} |  ",
            html.Strong("Galaxy_id: "), f"{galaxia['spec_key']} |  ",
            html.Strong("Offset: "), f"{sep_arcsec:.2f} arcsec"
        ])
    ], style={"padding": "10px", "backgroundColor": "#f0f4f8", "borderRadius": "5px"})

    return fig, info