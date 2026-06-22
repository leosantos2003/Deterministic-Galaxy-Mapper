1. validate.py (O Corretor de Provas)

Este script pega as nossas predições (sdss_clusters_final.csv) e faz um cross-match com os IDs do arquivo ipetroA_1 (NYU-VAGC).

Ele calcula a Pureza (quantas galáxias no nosso aglomerado são intrusas?).

Ele calcula a Recuperação (do aglomerado real catalogado, quantos % o nosso algoritmo conseguiu resgatar?).

Como funciona: Ele agrupa as galáxias por cluster_label predito, acha o group_id real dominante daquele cluster e tira a porcentagem de interseção.

2. grid_search.py (A Força Bruta Inteligente)

Como o universo é muito sensível a variações, nós não podemos chutar valores de parâmetros. Este script faz a automação do pipeline.

Ele testa centenas de combinações entre s_los (achatamento da linha de visão), min_samples (tamanho mínimo do aglomerado) e xi (fator de queda de densidade do OPTICS).

Para cada combinação, ele pré-processa os dados, roda o modelo e tira a nota no validate.py.

No final, ele calcula um "Score de Equilíbrio" (uma espécie de F1-Score) para nos dar a configuração ótima matemática que balanceia a Pureza e a Recuperação.

🚀 Como Executar o Pipeline Completo

Se você quiser rodar a validação do zero e ver o resultado no terminal, siga este passo a passo dentro da pasta src/:

Passo 1: Encontrar os melhores parâmetros (Opcional, demora alguns minutos)

python grid_search.py


Isso vai testar todas as combinações no espaço de busca e imprimir uma tabela gigante com o melhor Trade-off.

Passo 2: Rodar o Modelo (A KD-Tree)
Abra o model.py, garanta que os hiperparâmetros estão ajustados com os valores vencedores (ex: min_samples=5, xi=0.01) e rode:

python model.py


Isso gera o arquivo sdss_clusters_final.csv com as nossas 314 estruturas isoladas e o ruído marcado como -1.

Passo 3: Rodar a Validação Final
Com as predições geradas, peça a nota final:

python validate.py
