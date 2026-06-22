import pandas as pd
import matplotlib.pyplot as plt

# 1. Caminhos apontando para a estrutura do seu diretório
caminho_orig = 'day_1/data/millennium.csv'
caminho_mock = 'day_2/data/millennium_mock.csv'

print("Lendo os catálogos...")
# O parâmetro comment='#' ignora as linhas de log do SQL da Virgo Consortium
df_orig = pd.read_csv(caminho_orig, comment='#')
df_mock = pd.read_csv(caminho_mock, comment='#')

# 2. Configuração da Figura
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6), sharey=True)
fig.suptitle('Comparação de Coordenadas: Espaço Isotrópico vs. Distorção de Redshift', fontsize=14, y=1.02)

# Gráfico 1: Dados Originais
ax1.scatter(df_orig['x'], df_orig['z'], s=0.5, alpha=0.5, color='#2c3e50')
ax1.set_title('Catálogo Millennium Original', fontsize=12)
ax1.set_xlabel('Coordenada X (Mpc/h)', fontsize=11)
ax1.set_ylabel('Coordenada Z / Linha de Visão (Mpc/h)', fontsize=11)
ax1.grid(True, linestyle='--', alpha=0.5)

# Gráfico 2: Dados com Mock Z
ax2.scatter(df_mock['x'], df_mock['z'], s=0.5, alpha=0.5, color='#e74c3c')
ax2.set_title('Simulação Mock (Fingers of God)', fontsize=12)
ax2.set_xlabel('Coordenada X (Mpc/h)', fontsize=11)
ax2.grid(True, linestyle='--', alpha=0.5)

# 3. Garantir limites idênticos para evidenciar o alongamento visualmente
limite_x = (min(df_orig['x'].min(), df_mock['x'].min()), 
            max(df_orig['x'].max(), df_mock['x'].max()))
limite_z = (min(df_orig['z'].min(), df_mock['z'].min()), 
            max(df_orig['z'].max(), df_mock['z'].max()))

ax1.set_xlim(limite_x)
ax1.set_ylim(limite_z)
ax2.set_xlim(limite_x)
ax2.set_ylim(limite_z)

# 4. Salvar a figura em alta resolução (PDF vetorizado para o LaTeX)
plt.tight_layout()
plt.savefig('fingers_of_god.png', dpi=300, bbox_inches='tight')
print("Sucesso! Imagem 'fingers_of_god.png' gerada na raiz do projeto.")