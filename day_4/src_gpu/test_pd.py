import pandas as pd
print("Loading SDSS7...")#teste!
df_sdss = pd.read_csv('../data/SDSS7', sep='\s+', header=None, usecols=[0, 2, 3, 4], names=['galaxy_id', 'ra', 'dec', 'z_redshift'])
print("SDSS7 loaded, size:", len(df_sdss))

print("Loading ipetroA_1...")
df_ipetro = pd.read_csv('../data/ipetroA_1', sep='\s+', header=None, usecols=[0, 2], names=['galaxy_id', 'group_id'])
print("ipetroA_1 loaded, size:", len(df_ipetro))

df = pd.merge(df_sdss, df_ipetro, on='galaxy_id', how='inner')
print("Merged size:", len(df))
print(df.head())
