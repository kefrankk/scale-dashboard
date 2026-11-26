import numpy as np
import pandas as pd
from pathlib import Path
from astropy import units as u
from astropy.coordinates import SkyCoord
import src
from dash import html, dcc, callback, Input, Output, State


FILE_PATH_ABUNDANCE = str(Path.home()) + f'/tt5/DR18_sample/version7/SPLUS_version7_complete/scale_tabela_final_de_resultados_github_com_abundacia.parquet'
FILE_PATH = str(Path.home()) + f'/tt5/DR18_sample/version7/SPLUS_version7_complete/scale_tabela_final_de_resultados_github.parquet'

def load_cluster_list():
    # Lê APENAS a coluna 'cluster' (quase zero consumo de RAM)
    df_clusters = pd.read_parquet(FILE_PATH, columns=["cluster"])
    return sorted(df_clusters["cluster"].dropna().unique())


def load_positions():
    columns = [
        'spec_key', 'cluster', 'survey', 'ra', 'dec', 'redshift',
        'radius_Mpc', 'RA_J2000', 'DEC_J2000', 'z_spec', 'bpt_nii', "bpt_nii_x", "bpt_nii_y",
        'bpt_sii', 'bpt_sii_x', 'bpt_sii_y', 'sf_both', 'O3N2', 'R23', 'R3', 'N2', 'taylor_mass', 
        'OII3727', 'nii', 'oii', 'diff_velocity', 'diff_velocity_err',  'siiha', 'oiiihb',
        'TN2', 'density', 'marino13_o3n2', 'marino13_n2', 'pp04', 'pp04_n2', 'dt02', 'curti20_n2', 
        'curti20_o3n2', 'N_O_abundance', 'projected_distance', 'distance', 'distance_err', 
        'ha_luminosity', 'sfr', 'oii_luminosity', 'environment', 'ha_luminosity_log',
        'sigma_cl', 'R200', 'M200', 'Nwcls', 'Nmemb', 'Nmemb_wR200'
    ]

    return pd.read_parquet(
        FILE_PATH_ABUNDANCE,
        engine='pyarrow', columns=columns
    )

def load_positions_filtered(cluster):

    columns = [
        'spec_key', 'cluster', 'survey', 'ra', 'dec', 'redshift',
        'radius_Mpc', 'RA_J2000', 'DEC_J2000', 'z_spec', 'bpt_nii', "bpt_nii_x", "bpt_nii_y",
        'bpt_sii', 'bpt_sii_x', 'bpt_sii_y', 'O3N2', 'R23', 'R3', 'N2', 'taylor_mass', 
        'OII3727', 'nii', 'oii', 'diff_velocity', 'diff_velocity_err', 'siiha', 'oiiihb',
        'TN2', 'density', 'marino13_o3n2', 'marino13_n2', 'pp04', 'pp04_n2', 'dt02', 'curti20_n2', 
        'curti20_o3n2', 'N_O_abundance', 'projected_distance', 'distance', 'distance_err', 
        'ha_luminosity', 'sfr', 'oii_luminosity', 'environment', 'ha_luminosity_log',
        'sigma_cl', 'R200', 'M200', 'Nwcls', 'Nmemb', 'Nmemb_wR200'
    ]    
    
    if not cluster:
        cluster_list = load_cluster_list()
        return pd.read_parquet(
            FILE_PATH_ABUNDANCE,
            engine='pyarrow', columns=columns, 
            filters=[("cluster", "in", list(cluster_list[0]))]
        )
    else:

        return pd.read_parquet(
            FILE_PATH_ABUNDANCE,
            engine='pyarrow', columns=columns, 
            filters=[("cluster", "in", [cluster])]
        )


def load_spectra(selected_cluster):
    columns = [
        'spec_key', 'cluster', 'survey', 'ra', 'dec', 'redshift',
        'wave', 'observed', 'stellar', 'continuum', 'model'
    ]

    if not selected_cluster:
        return pd.DataFrame(columns=columns)

    # Lê APENAS as colunas desejadas e APENAS as linhas dos clusters escolhidos
    df = pd.read_parquet(
        FILE_PATH,
        columns=columns,
        filters=[("cluster", "in", list(selected_cluster))]
    )
    return df



def load_nearest_galaxy(ra, dec, radius_arcsec=1):
    
    # Converte qualquer formato digitado para graus decimais (deg)
    try:
        ra_deg, dec_deg = src.utils.parse_coordinates_to_deg(ra, dec)
    except Exception:
        return html.Span(
            "Invalid RA or Dec. Try decimal or sexagesimal.",
            style={"color": "#b00020", "fontWeight": "bold"}
        )

    radius_degree = radius_arcsec / 3600
    delta_dec = radius_degree
    delta_ra = radius_degree / np.cos(np.deg2rad(dec_deg))
    
    filtros = [
        ("ra", ">=", ra - delta_ra),
        ("ra", "<=", ra + delta_ra),
        ("dec", ">=", dec - delta_dec),
        ("dec", "<=", dec + delta_dec),
    ]    

    # Ajuste os nomes das colunas conforme o seu arquivo Parquet
    colunas_espectro = [
        "spec_key", "ra", "dec", "cluster", "redshift",
        "wave",
        "observed",      # Espectro observado
        "stellar",  # Componente estelar
        "model",      # Componente do gás (linhas de emissão)
        "continuum"     # Modelo total (estelar + gás)
    ]

    df_vizinhas = pd.read_parquet(
        FILE_PATH,
        columns=colunas_espectro,
        filters=filtros
    )

    if df_vizinhas.empty:
        return None, None

    dra = (df_vizinhas["ra"] - ra_deg) * np.cos(np.deg2rad(dec_deg))
    ddec = df_vizinhas["dec"] - dec_deg
    sep_arcsec = np.hypot(dra, ddec) * 3600.0

    idx_mais_proxima = sep_arcsec.idxmin()
    return df_vizinhas.loc[idx_mais_proxima], sep_arcsec.loc[idx_mais_proxima]