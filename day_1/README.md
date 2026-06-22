## Documentação do progresso

## Dia 1:

- Objetivo inicial foi processar dados espaciais brutos usando coordenadas cartesianas puras, sem aplicar nenhuma correção astronômica ou fator de escala.

- Intenção foi testar os algoritmos **algoritmos de clusterização baseados em densidade 'DBSCAN' e 'OPTICS'** para validar se eles conseguiriam isolar aglomerados de galáxias e calcular suas métricas iniciais antes de introduzir distorções (como o _redshift_) ou otimizações.

    - Foram criados `src/main.py`, `src/metrics.py` e `src/clustering.py`, os primeiros scripts funcionais do pipeline computacional.

    - O pipeline conseguiu carregar os dados e separar com sucesso o ruído de fundo dos agrupamentos, comparando as predições com o gabarito real (`haloId`).

    - O projeto obteve os primeiros resultados métricos concretos para servir de ponto de partida.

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
└── papers/
    ├── <paper_1_name>.pdf
    ├── <paper_2_name>.pdf
    └── <paper_3_name>.pdf
```

- `data/millenium.csv`:
    - Catálogo inicial de dados astronômicos. Contém as posições espaciais cartesianas das galáxias. Coordenadas `x`, `y` e `z`, além do identificador do aglomerado ao qual pertencem, `haloId`.

- `src/main.py`:
    - Orquestrador do pipeline. Começa importando as funções necessárias dos outros módulos (`calculate_soft_criteria` e `extract_parent_clusters`).
    - Carrega os dados de `data/millennium.csv`, separando as coordenadas espaciais (`x`, `y`, `z`) na matriz `X` e os rótulos reais dos aglomerados na variável `true_labels` através da coluna `haloId`.
    - Execução do **DBSCAN**:
        - O modelo é inicializado com `eps=0.2` e `min_samples=2` utilizando a métrica euclidiana. O método `fit_predict(X)` é chamado para treinar o algoritmo e obter imediatamente as predições (identificando ruídos e clusters).
    - Execução do **OPTICS**:
        - O modelo é configurado com `max_eps=0.25` e `min_samples=3`. Após treinar o modelo com `fit(X)`, o script delega a extração dos agrupamentos para a função importada `extract_parent_clusters`.
    - Por fim, o script calcula as taxas de **Pureza** e **Recuperação** para ambos os modelos, delegando essa tarefa para a função `calculate_soft_criteria`, e imprime os resultados no terminal.

- `src/clustering.py`:
    - Isola a lógica específica para lidar com a complexidade do algoritmo OPTICS.
    - Contém a função `extract_parent_clusters`, que utiliza a função `cluster_optics_xi` do `scikit-learn` para processar a estrutura hierárquica e o gráfico de "alcançabilidade" (`reachability`) gerado pelo OPTICS.
    - A função varre a lista de clusters identificados, verificando os índices de início (`start`) e fim (`end`) de cada um. O objetivo é filtrar rigorosamente os "clusters pais", ou seja, aqueles que não são sub-clusters contidos dentro de um agrupamento maior, garantindo a delimitação correta dos aglomerados de galáxias.

- `src/metrics.py`:
    - Dedicado exclusivamente à avaliação da qualidade do agrupamento.
    - Contém a função `calculate_soft_criteria`, que compara os rótulos preditos pelos algoritmos com os rótulos reais (`true_labels`).
    - A função aplica regras brandas (`soft criteria`): avalia se uma predição é "Pura" exigindo que pelo menos 2/3 (66%) dos seus pontos pertençam ao mesmo grupo real, e avalia se um grupo real foi "Recuperado" exigindo que pelo menos 1/2 (50%) dos seus pontos tenham sido identificados num único cluster predito. A função devolve então as taxas finais de Pureza e Recuperação.

- Resultados obtidos:

```bash
DBSCAN:
Purity:   71.9%
Recovery: 78.2%

OPTICS:
Purity:   61.0%
Recovery: 73.2%
```
