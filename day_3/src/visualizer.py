import pandas as pd
import plotly.express as px

df = pd.read_csv('../data/sdss_clusters_final.csv')

df['cluster_label'] = df['cluster_label'].astype(str)
df.loc[df['cluster_label'] == '-1', 'cluster_label'] = 'Ruído de Fundo'

fig = px.scatter_3d(
    df, x='X_transverse', y='Y_transverse', z='Z_scaled',
    color='cluster_label',
    title='Mapeamento 3D da Teia Cósmica (DBSCAN/sOPTICS Otimizado)',
    opacity=0.8,
    color_discrete_map={'Ruído de Fundo': 'lightgray'} 
)
fig.update_traces(marker=dict(size=3))
fig.write_html("../data/universo_3d.html")
print("Visualização 3D gerada em ../data/universo_3d.html. Abra-a no navegador!")