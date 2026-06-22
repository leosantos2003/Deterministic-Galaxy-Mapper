import pandas as pd
import numpy as np #teste!

def main():
    print("Carregando catálogo SDSS7...")
    # sdss7 cols: 1: ID, 3: ra, 4: dec, 5: redshift
    df_sdss = pd.read_csv(
        "../data/SDSS7", 
        sep='\s+', 
        header=None, 
        usecols=[0, 2, 3, 4], 
        names=['galaxy_id', 'ra', 'dec', 'z_redshift']
    )
    print(f"SDSS7 carregado: {len(df_sdss)} galáxias.")

    print("Carregando catálogo de grupos ipetroA_1...")
    # ipetroA_1 cols: 1: ID, 3: group id
    df_ipetro = pd.read_csv(
        "../data/ipetroA_1", 
        sep='\s+', 
        header=None, 
        usecols=[0, 2], 
        names=['galaxy_id', 'group_id']
    )
    print(f"ipetroA_1 carregado: {len(df_ipetro)} galáxias.")

    # Cruzando os dados
    df = pd.merge(df_sdss, df_ipetro, on='galaxy_id', how='inner')
    print(f"Tamanho após merge: {len(df)} galáxias.")

    # Convertendo group_id 0 para -1 (ruído), seguindo o padrão dos dias anteriores
    df['haloId'] = df['group_id'].apply(lambda x: -1 if x == 0 else x)

    # Filtrar amostra contígua para viabilizar OPTICS (que é O(N^2))
    # Vamos pegar uma "fatia" do céu:
    # Escolhendo uma região arbitrária densa
    # ra em torno de 130-150, dec em torno de 0-10, z <= 0.1
    df_slice = df[
        (df['ra'] >= 130) & (df['ra'] <= 160) &
        (df['dec'] >= -5) & (df['dec'] <= 15) &
        (df['z_redshift'] >= 0.01) & (df['z_redshift'] <= 0.05)
    ].copy()
    
    print(f"Tamanho da amostra filtrada: {len(df_slice)} galáxias.")

    # Se a amostra for muito grande ou muito pequena, podemos ajustar no futuro.
    # Garantir um número na faixa de 5k a 15k
    if len(df_slice) > 15000:
        df_slice = df_slice.sample(15000, random_state=42)
    
    # Conversão de Coordenadas (Esférico Observacional -> Cartesiano 3D)
    # Distância Comóvel (Aproximação Hubble d = c*z / H_0)
    c = 300000.0  # km/s
    H_0 = 70.0    # km/s/Mpc
    
    # Raio (distância)
    r = (c * df_slice['z_redshift']) / H_0
    
    # Angulos em radianos
    ra_rad = np.radians(df_slice['ra'])
    dec_rad = np.radians(df_slice['dec'])
    
    # Coordenadas Cartesianas
    df_slice['x'] = r * np.cos(dec_rad) * np.cos(ra_rad)
    df_slice['y'] = r * np.cos(dec_rad) * np.sin(ra_rad)
    df_slice['z'] = r * np.sin(dec_rad)
    
    # Selecionar as colunas finais
    final_cols = ['galaxy_id', 'x', 'y', 'z', 'haloId', 'ra', 'dec', 'z_redshift']
    df_final = df_slice[final_cols]
    
    output_path = "../data/sdss_processed.csv"
    df_final.to_csv(output_path, index=False)
    print(f"Dados processados e salvos em: {output_path}")

if __name__ == "__main__":
    main()
