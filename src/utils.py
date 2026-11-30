
# src/utils.py
import src
import numpy as np
import pandas as pd
import astropy.units as u
import plotly.graph_objects as go
from astropy.cosmology import Planck18
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM

def parse_coordinates_to_deg(ra_str, dec_str):
    """
    Aceita RA e Dec em qualquer formato comum (decimal ou sexagesimal)
    e retorna (ra_deg, dec_deg) como floats em graus.
    """
    ra_clean = str(ra_str).strip()
    dec_clean = str(dec_str).strip()

    try:
        # 1. Tenta ler diretamente como graus decimais (ex: "202.4695", "-47.1952")
        ra_deg = float(ra_clean)
        dec_deg = float(dec_clean)
        coord = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    except ValueError:
        # 2. Se contiver ":", "h", "m", "s" ou espaços (ex: "13:29:52.7" e "+47:11:43")
        # Assume que RA está em horas (hourangle) e Dec em graus (deg)
        coord = SkyCoord(ra_clean, dec_clean, unit=(u.hourangle, u.deg), frame="icrs")

    return float(coord.ra.deg), float(coord.dec.deg)


def generate_r200_circle(ra_center, dec_center, r200_mpc, z,
                         n_points=200, cosmology=Planck18):
    """
    Generate the angular boundary corresponding to R200 on the sky.

    Parameters
    ----------
    ra_center : float
        Cluster center RA in degrees.
    dec_center : float
        Cluster center Dec in degrees.
    r200_mpc : float
        Physical R200 radius in Mpc.
    z : float
        Cluster redshift.
    n_points : int
        Number of points defining the circle.
    cosmology : astropy.cosmology
        Cosmological model.

    Returns
    -------
    ra_circle, dec_circle : ndarray
        RA and Dec coordinates in degrees.
    """


    # Angular diameter distance
    cosmo = FlatLambdaCDM(H0=70, Om0=0.3)
    da = cosmo.angular_diameter_distance(z)
    print('da:', da)
    
    # Angular radius
    theta = (r200_mpc * u.Mpc / da).to(u.rad,
                                    equivalencies=u.dimensionless_angles())

    # Cluster center
    center = SkyCoord(
        ra=ra_center * u.deg,
        dec=dec_center * u.deg,
        frame='icrs'
    )

    # Position angles
    pa = np.linspace(0, 360, n_points) * u.deg

    # Generate spherical offset coordinates
    circle = center.directional_offset_by(pa, theta)

    return circle.ra.deg, circle.dec.deg




def add_mass_bins(df, bin_step):
    """Cria a coluna discreta mass_bin com o passo escolhido (0.3, 0.5 ou 1.0)."""
    df = df.copy()
    m_min = np.floor(df["taylor_mass"].min() * 2) / 2
    m_max = np.ceil(df["taylor_mass"].max() * 2) / 2

    if np.isnan(m_min) or np.isnan(m_max) or m_min >= m_max:
        bins = np.arange(6.0, 12.0 + bin_step, bin_step)
    else:
        bins = np.round(np.arange(m_min, m_max + bin_step, bin_step), 2)

    labels_bins = [f"[{bins[i]:.1f}, {bins[i+1]:.1f})" for i in range(len(bins) - 1)]
    df["mass_bin"] = pd.cut(df["taylor_mass"], bins=bins, labels=labels_bins, include_lowest=True)
    df["mass_bin"] = df["mass_bin"].astype(str).replace("nan", "No Mass")
    return df

def style_figure(fig):

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        # font=dict(color="black")
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#EAEAEA",
        showline=False,
        linecolor="gray"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EAEAEA",
        showline=False,
        linecolor="gray"
    )

    return fig


def plot_bpt_nii_plotly(df):

    fig = go.Figure()

    # --------------------------------------------------
    # Linhas diagnósticas
    # --------------------------------------------------

    x0 = np.arange(135) * 0.01 - 1.49
    ka = 0.61 / (x0 - 0.05) + 1.3

    x1 = np.arange(200) * 0.01 - 1.49
    kw = 0.61 / (x1 - 0.47) + 1.19

    x2 = np.arange(100) * 0.01 - 0.1999
    y2 = 1.01 * x2 + 0.48

    fig.add_trace(
        go.Scatter(
            x=x0, y=ka,
            mode="lines",
            line=dict(color="black", width=1),
            name="Kauffmann+03"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=x1, y=kw,
            mode="lines",
            line=dict(color="black", width=1, dash="dash"),
            name="Kewley+01"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=x2, y=y2,
            mode="lines",
            line=dict(color="black", width=1),
            name="Cid Fernandes+10"
        )
    )

    # --------------------------------------------------
    # Galáxias
    # --------------------------------------------------

    classes = {
    "sf": "royalblue",
    "trans": "mediumpurple",
    "liner": "orange",
    "seyfert": "darkred"
    }

    for klass, color in classes.items():

        sel = df["bpt_nii"] == klass

        fig.add_trace(
            go.Scatter(
                x = df.loc[sel, "bpt_nii_x"],
                y = df.loc[sel, "bpt_nii_y"],
                mode="markers",
                name=klass,
                marker=dict(
                    color=color,
                    size=6
                ),
                customdata=df.loc[sel, ['spec_key', 'cluster', 'bpt_nii']],
                hovertemplate = 
                "Galaxy: %{customdata[0]}<br>"
                "Cluster: %{customdata[1]}</br>"
                "Classification: %{customdata[2]}</br>"
                'log([NII]/Hα): %{x:3f}<br>'
                'log([OIII]/Hβ): %{y:3f}<extra></extra>'
            )
        )


    # --------------------------------------------------
    # Rótulos
    # --------------------------------------------------

    fig.add_annotation(
        x=-0.3,
        y=1.2,
        text="Seyfert",
        showarrow=False
    )

    fig.add_annotation(
        x=0.10,
        y=-0.2,
        text="LINER",
        showarrow=False
    )

    fig.add_annotation(
        x=-0.1,
        y=-1.0,
        text="TO",
        showarrow=False
    )

    fig.add_annotation(
        x=-1.0,
        y=-1.0,
        text="SF",
        showarrow=False
    )

    fig.update_layout(
        xaxis_title='log([NII]/Hα)',
        yaxis_title='log([OIII]/Hβ)',
        xaxis_range=[-2, 0.5],
        yaxis_range=[-1.5, 1.5],
        template="plotly_white",
        width=700,
        height=600
    )

    return fig


def plot_bpt_sii_plotly(df):

    fig = go.Figure()

    # --------------------------------------------------
    # Linhas diagnósticas
    # --------------------------------------------------

    # equations of BPT Diagram Diagnostic OIII e SII
    x00 = np.linspace(-1, 0.2)
    sf  = 0.72 / (x00 - 0.32) + 1.30

    x11 = np.linspace(-0.315, 0.5)
    sy  = 1.89 * x11 + 0.76


    fig.add_trace(
        go.Scatter(
            x=x00, y=sf,
            mode="lines",
            line=dict(color="black", width=1),
            name="Kauffmann+03"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=x11, y=sy,
            mode="lines",
            line=dict(color="black", width=1, dash="dash"),
            name="Kewley+01"
        )
    )

    # --------------------------------------------------
    # Galáxias
    # --------------------------------------------------

    classes = {
    "sf": "royalblue",
    "liner": "orange",
    "seyfert": "darkred"
    }

    for klass, color in classes.items():

        sel = df["bpt_sii"] == klass

        fig.add_trace(
            go.Scatter(
                x = df.loc[sel, "bpt_sii_x"],
                y = df.loc[sel, "bpt_sii_y"],
                mode="markers",
                name=klass,
                marker=dict(
                    color=color,
                    size=6
                ),
                customdata=df.loc[sel, ['spec_key', 'cluster', 'bpt_sii']],
                hovertemplate = 
                "Galaxy: %{customdata[0]}<br>"
                "Cluster: %{customdata[1]}</br>"
                'Classification: %{customdata[2]}</br>'
                'log([SII]/Hα): %{x:3f}<br>'
                'log([OIII]/Hβ): %{y:3f}<extra></extra>'
            )
        )


    # --------------------------------------------------
    # Rótulos
    # --------------------------------------------------

    fig.add_annotation(
        x=-0.3,
        y=1.2,
        text="Seyfert",
        showarrow=False
    )

    fig.add_annotation(
        x=0.10,
        y=-0.2,
        text="LINER",
        showarrow=False
    )

    fig.add_annotation(
        x=-1.0,
        y=-1.0,
        text="SF",
        showarrow=False
    )

    fig.update_layout(
        xaxis_title='log([SII]/Hα)',
        yaxis_title='log([OIII]/Hβ)',
        xaxis_range=[-1.5, 0.5],
        yaxis_range=[-1.5, 1.5],
        template="plotly_white",
        width=700,
        height=600
    )

    return fig



