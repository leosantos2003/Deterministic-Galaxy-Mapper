import pandas as pd
import numpy as np

def prepare_catalog(input_file, output_file, s_los=0.5):
    print("A carregar catálogo SDSS7...")
    # Lemos os dados brutos (sem o gabarito ipetroA_1 nesta fase)
    df_sdss = pd.read_csv(
        input_file,
        sep='\s+',
        header=None,
        usecols=[0, 2, 3, 4],
        names=['galaxy_id', 'ra', 'dec', 'z_redshift']
    )

    # Filtramos a "fatia" do céu definida anteriormente
    df_slice = df_sdss[
        (df_sdss['ra'] >= 130) & (df_sdss['ra'] <= 160) &
        (df_sdss['dec'] >= -5) & (df_sdss['dec'] <= 15) &
        (df_sdss['z_redshift'] >= 0.01) & (df_sdss['z_redshift'] <= 0.05)
    ].copy()

    # Constantes Cosmológicas
    c = 300000.0  # km/s
    H_0 = 70.0    # km/s/Mpc

    # 1. Distância Radial (Aproximação de Hubble)
    # No modelo Flat-Sky, a distância radial é mapeada no eixo Z
    df_slice['Z_radial'] = (c * df_slice['z_redshift']) / H_0

    # 2. Coordenadas Transversais (X e Y)
    ra_mean = np.radians(df_slice['ra'].mean())
    dec_mean = np.radians(df_slice['dec'].mean())
    ra_rad = np.radians(df_slice['ra'])
    dec_rad = np.radians(df_slice['dec'])

    df_slice['X_transverse'] = df_slice['Z_radial'] * (ra_rad - ra_mean) * np.cos(dec_mean)
    df_slice['Y_transverse'] = df_slice['Z_radial'] * (dec_rad - dec_mean)

    # 3. A Correção Astrofísica: Achatamos o eixo Z antes da clusterização
    df_slice['Z_scaled'] = df_slice['Z_radial'] * s_los

    # Guardamos as coordenadas preparadas
    df_slice = df_slice[['galaxy_id', 'X_transverse', 'Y_transverse', 'Z_scaled']]
    df_slice.to_csv(output_file, index=False)
    print(f"Ficheiro guardado com {len(df_slice)} galáxias prontas para a KD-Tree.")

if __name__ == "__main__":
    prepare_catalog("../data/SDSS7", "../data/sdss_prepared.csv", s_los=0.5)