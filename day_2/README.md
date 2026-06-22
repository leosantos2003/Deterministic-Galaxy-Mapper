## Documentação do progresso

## Dia 2:

- O objetivo foi aproximar o pipeline computacional das condições e desafios encontrados na astrofísica observacional real, introduzindo distorções físicas e soluções matemáticas anisotrópicas.

- O movimento das galáxias dentro de um aglomerado introduz uma componente de velocidade peculiar que corrompe a estimativa de distância via _redshift_. Isso gera um alongamento artificial dos aglomerados na direção do observador, um efeito visual conhecido como _"Fingers of God"_.
    - Foi criado um gerador de dados (o script `generate_mock.py`) que aplica uma distorção no dataset original para simular um catálogo mais realista (`millennium_mock.csv`).
    - Tentativa de provar que métricas espaciais isotrópicas puras (como a distância Euclidiana padrão usada pelo DBSCAN e OPTICS comuns) falham severamente quando os aglomerados sofrem esse estiramento geométrico.
    - O **sOPTICS** foi implementado e otimizado. Foi desenvolvida uma métrica de distância personalizada que aplica um fator de escala na linha de visão ($s_{los}$) para neutralizar a distorção.
    - Foi integrado um mecanismo de busca em grade (`Grid Search`) para automatizar a descoberta dos melhores hiperparâmetros do modelo, priorizando a taxa de Recuperação dos grupos galácticos.

- Estrutura de pastas e arquivos:

```
Deterministic-Galaxy-Mapper-copia/
├── LICENSE
├── Proposta_de_pesquisa.pdf
├── README.md
├── day_1/
│   ├── data/
│   │   └── millennium.csv
│   └── src/
│       ├── clustring.py
│       ├── main.py
│       └── metrics.py
├── day_2/
│   ├── data/
│   │   └── millennium_mock.csv
│   └── src/
│       ├── clustring.py
│       ├── generate_mock.py
│       ├── main.py
│       └── metrics.py
└── papers/
    ├── <paper_1_name>.pdf
    ├── <paper_2_name>.pdf
    └── <paper_3_name>.pdf
```

- `src/generate_mock.py`:
    - Carrega as coordenadas do arquivo original e agrupa as galáxias com base em sua identidade real (`haloId`).
    - Para simular o espalhamento físico, o algoritmo assume que a linha de visão do observador está alinhada paralelamente ao eixo `z`.
    - O script extrai uma amostragem aleatória baseada em uma distribuição normal (com média 0.0 e desvio padrão 0.4) para cada galáxia pertencente a um aglomerado válido (excluindo o ruído -1).
    - Essa perturbação é somada diretamente à coordenada `z` original, gerando o efeito de estiramento e salvando o resultado em `data/millennium_mock.py`.

- `src/main.py`:
    - Faz a leitura de millennium_mock.csv e submete a matriz de dados distorcida aos testes de controle (DBSCAN e OPTICS Euclidianos padrão) para fins de comparação métrica.
    - Para contornar a sensibilidade dos algoritmos de densidade a parâmetros arbitrários, o código implementa uma varredura sistemática utilizando malhas de parâmetros aninhadas. Ele testa exaustivamente os valores de atenuação da linha de visão $s_{los} \in [0.3, 0.5, 0.7]$ cruzados com os limiares de densidade de vizinhança `min_samples` $\in [3, 4, 5]$.
    - A cada iteração da busca em grade, o algoritmo ajusta um modelo OPTICS injetando a métrica customizada gerada pelo módulo de clusterização, extrai os clusters pais e afere o desempenho. O algoritmo monitora os indicadores e salva na memória a combinação exata de parâmetros que maximiza a recuperação dos aglomerados, exibindo o veredito otimizado no console.

- `src/clustering.py`:
    - Mantém a função `extract_parent_clusters` (responsável por filtrar a árvore hierárquica do OPTICS e extrair apenas os agrupamentos de nível superior) e introduz a função modificada `get_soptics_metric(s_los)`, que é uma função geradora (`factory`) que constrói e retorna uma função de cálculo de distância customizada e anisotrópica para o configurador do OPTICS.
    - Ao invés de aplicar a equação Euclidiana tradicional, a nova métrica isola a distância no plano transversal ($\Delta x^2 + \Delta y^2$) e aplica o fator de escala multiplicativo $s_{los}$ sobre a diferença absoluta medida na linha de visão ($|\Delta z|$) antes de elevá-la ao quadrado:
        $$d = \sqrt{(u_x - v_x)^2 + (u_y - v_y)^2 + (s_{los} \cdot |u_z - v_z|)^2}$$
    - Essa ponderação reduz artificialmente o peso do distanciamento no eixo Z, permitindo que galáxias que foram visualmente afastadas pelo efeito _Fingers of God_ ainda sejam reconhecidas como vizinhas densas pelo algoritmo.

- `src/metrics.py`:
    - Idêntico à implementação do Dia 1. Calcula os índices de Pureza e Recuperação baseando-se estritamente nas regras de validação branda (`soft criteria`), validando o ganho de desempenho obtido pelo sOPTICS otimizado em relação às abordagens clássicas.


- Resultados obtidos:

```
DBSCAN:
Purity:   74.4%
Recovery: 35.2%

OPTICS:
Purity:   63.8%
Recovery: 46.8%

sOPTICS:
Purity:   67.7%
Recovery: 38.0%

Optimized sOPTICS:
Parameters: s_los=0.5, min_samples=3
Purity:   53.3%
Recovery: 58.2%
```

- Interpretação dos resultados:

    - **DBSCAN** (Purity: 74.4% | Recovery: 35.2%):
        - Obteve a maior pureza de todos os testes, mas a pior taxa de recuperação.
        - O DBSCAN utilizou a métrica Euclidiana padrão. Como os aglomerados foram artificialmente esticados no eixo z, a densidade global do aglomerado caiu consideravelmente na direção da linha de visão do observador. O DBSCAN, que possui um raio de busca rígido, não conseguiu perceber a conexão entre as galáxias que foram "afastadas" por essa ilusão de ótica. Ele acabou identificando apenas os "núcleos" superdensos e não distorcidos dos aglomerados. Isso gerou grupos extremamente limpos (alta Pureza), mas fragmentou o aglomerado original em vários pedaços não conectados (baixíssima Recuperação).

    - **OPTICS** (Purity: 63.8% | Recovery: 46.8%):
        - Houve queda na pureza, mas uma melhora moderada na recuperação em comparação com o DBSCAN.
        - O OPTICS também utilizou a métrica Euclidiana padrão. No entanto, diferente do DBSCAN, o OPTICS é desenhado para encontrar agrupamentos de densidades variáveis através da extração de uma hierarquia espacial. Devido a essa flexibilidade de lidar com variações de densidade, ele conseguiu conectar algumas galáxias que o DBSCAN havia descartado, elevando a recuperação. Contudo, ao ser mais flexível utilizando uma métrica isotrópica (que trata todas as direções de forma igual), ele acabou absorvendo alguns pontos de ruído próximos, o que explica a queda da pureza.

    - **sOPTICS** (Purity: 67.7% | Recovery: 38.0%):
        - Embora o algoritmo correto tenha sido introduzido, sua taxa de recuperação foi frustrante (apenas 38%), perdendo até mesmo para o OPTICS clássico.
        - Foi aplicada a função de métrica customizada que multiplica a distância no eixo z por um fator de escala ($s_{los}$) para tentar neutralizar o estiramento. O problema reside nos parâmetros não calibrados: no script, esta primeira versão do sOPTICS foi instanciada com um limiar rígido de vizinhança (`min_samples=6`), o dobro do utilizado no modelo OPTICS padrão. Mesmo mitigando a distância no eixo Z, exigir a presença de 6 vizinhos para formar uma região densa em um espaço altamente disperso pelo _redshift_ foi uma restrição muito severa. O algoritmo foi rigoroso demais, resultando em boa pureza, mas falhando em resgatar a estrutura esticada do aglomerado.

    - **Optimized sOPTICS** (Purity: 53.3% | Recovery: 58.2%):
        - A recuperação deu um salto expressivo (sendo a melhor dentre as abordagens no espaço distorcido), custando a queda da pureza.
        - Através do Grid Search, o algoritmo encontrou o equilíbrio matemático para a amostra ao combinar um achatamento do eixo da linha de visão pela metade (`s_los=0.5`) com uma flexibilização da exigência de densidade (`min_samples=3`). A redução do `min_samples` permitiu que o algoritmo conectasse as "pontes" mais ralas e esparsas criadas pelo estiramento da simulação. O sucesso em resgatar (Recuperação de 58.2%) as partes distantes do aglomerado prova a eficácia do achatamento da métrica. A queda para 53.3% de pureza é um efeito colateral matemático esperado e aceitável: ao encurtar artificialmente as distâncias no eixo Z para unir as galáxias do mesmo grupo, inevitavelmente algumas galáxias de fundo (ruídos que estavam "atrás" ou "na frente" do aglomerado) também são puxadas matematicamente para mais perto, sendo englobadas pelo cluster.
