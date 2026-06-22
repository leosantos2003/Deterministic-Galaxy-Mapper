# **Mapeamento 3D da Teia Cósmica: Uma Abordagem Determinística e Baseada em Densidade para Identificação de Aglomerados Galácticos com Correção de Distorção de Redshift**

**Autores:** Leonardo Rocha dos Santos, Miguel Dutra Fontes Guerra  
**Instituição:** Instituto de Informática -- Universidade Federal do Rio Grande do Sul (UFRGS) | Porto Alegre, RS, Brasil  
**Disciplina:** INF99003 - Projeto em Ciência e Inovação  
**Data:** Junho de 2026

---

## Resumo
Na cosmologia observacional, a conversão direta do *redshift* em distâncias espaciais gera distorções geométricas conhecidas como *Fingers of God*. Este projeto implementou um *pipeline* determinístico de agrupamento espacial baseado em densidade para mitigar esse efeito e mapear a Teia Cósmica em 3D. A pesquisa evoluiu a partir de dados teóricos ideais da Simulação do Milênio, passou por cenários de distorção simulada e culminou no processamento do catálogo observacional SDSS DR7. Para manter a complexidade computacional em $\mathcal{O}(n \log n)$ via estruturas KD-Tree, adotou-se a Aproximação de Céu Plano (*Flat-Sky*), transferindo a correção anisotrópica ($s_{los}$) para a etapa de pré-processamento. A validação cruzada com o catálogo de valor agregado NYU-VAGC comprovou a eficácia topológica do modelo, alcançando uma Recuperação média de 83,38% na identificação de 314 aglomerados densos, e o projeto entregou com sucesso o módulo de visualização 3D interativa. Contudo, a métrica apresentou limitações inerentes na Pureza média (19,16%), evidenciando os desafios enfrentados pela equipe e a dificuldade de algoritmos puramente espaciais em isolar galáxias orbitais periféricas do ruído cósmico de fundo.

### Abstract
In observational cosmology, the direct conversion of redshift into spatial distances generates geometric distortions known as Fingers of God. This project implemented a deterministic density-based spatial clustering pipeline to mitigate this effect and map the Cosmic Web in 3D. The research evolved from ideal theoretical data of the Millennium Simulation, progressed through simulated distortion scenarios, and culminated in the processing of the SDSS DR7 observational catalog. To maintain computational complexity at $\mathcal{O}(n \log n)$ via KD-Tree structures, the Flat-Sky Approximation was adopted, transferring the anisotropic correction ($s_{los}$) to the pre-processing stage. Cross-validation with the NYU-VAGC value-added catalog proved the model's topological efficacy, reaching an average Recall of 83.38% in identifying 314 dense clusters, and the project successfully delivered the proposed interactive 3D visualization module. However, the metric presented inherent limitations in average Purity (19.16%), highlighting the challenges faced by the team and the challenge of purely spatial algorithms in isolating peripheral orbital galaxies from background cosmic noise.

---

## 1. Introdução
A visualização do universo em duas dimensões impõe severas limitações à cosmologia extragaláctica, visto que galáxias separadas por bilhões de anos-luz de profundidade podem parecer falsamente conectadas no céu noturno. A técnica padrão para contornar essa projeção é a conversão do desvio para o vermelho (*redshift*) em distância tridimensional ao longo da linha de visão do observador (Abazajian et al., 2009). Contudo, o movimento peculiar (velocidade interna) das galáxias dentro de seus agrupamentos gravitacionais corrompe essa estimativa geométrica, induzindo um alongamento artificial dos aglomerados conhecido como efeito *Fingers of God*.

Enquanto grande parte das abordagens contemporâneas recorre a arquiteturas que operam como modelos opacos de baixa interpretabilidade arquitetural, o presente trabalho propôs a construção de um *pipeline* analítico de código aberto[^1], rastreável e puramente matemático. O projeto objetivou processar catálogos brutos, aplicar conversões trigonométricas cosmológicas, otimizar buscas por vizinhança utilizando indexação *KD-Tree*, injetar correções matemáticas de escala e culminar em uma visualização interativa capaz de segmentar a teia cósmica do ruído espacial.

[^1]: O código-fonte completo da solução algorítmica, scripts de pré-processamento de dados cosmológicos e o motor de renderização 3D estão disponíveis publicamente sob licença de código aberto no repositório: https://github.com/minguell/Deterministic-Galaxy-Mapper

---

## 2. Metodologia e Desenvolvimento

### 2.1. Dados de Controle: A Simulação do Milênio
O desenvolvimento inicial priorizou o estabelecimento de uma linha de base (*baseline*) computacional utilizando dados espaciais astronômicos em coordenadas cartesianas puras ($x, y, z$). Para isso, utilizou-se dados derivados da **Simulação do Milênio** (*Millennium Simulation*) (Springel et al., 2005), um modelo computacional teórico concebido pelo consórcio astrofísico *Virgo*. Por ser sintético, este conjunto de dados atua como um gabarito perfeito, fornecendo posições espaciais ideais e livres de erros ópticos ou instrumentais.

Para avaliar essa linha de base, dois algoritmos clássicos foram empregados: o **DBSCAN** (Density-Based Spatial Clustering of Applications with Noise) e o **OPTICS** (Ordering Points To Identify the Clustering Structure). O DBSCAN é um algoritmo de agrupamento que atua conectando regiões contíguas de alta densidade de pontos através de um raio de alcance, rotulando pontos em regiões esparsas como ruído. O OPTICS é uma generalização do DBSCAN que contorna a dependência de um raio fixo criando uma ordenação hierárquica do banco de dados, sendo mais robusto a agrupamentos com densidades variáveis. Ambos os algoritmos foram aplicados no conjunto da Simulação do Milênio para validar, através de critérios brandos, suas capacidades nativas de separar as estruturas galácticas antes da exposição às distorções empíricas.

### 2.2. Distorção Espacial (*Mock*) e a Métrica sOPTICS
Para aproximar o modelo das condições observacionais da astrofísica, o *pipeline* gerou um catálogo sintético distorcido (*Mock*). O algoritmo alinhou artificialmente a linha de visão do observador ao eixo $z$ e introduziu uma perturbação gaussiana (com média 0.0 e desvio padrão 0.4) sobre esta coordenada, emulando o estiramento característico do *Fingers of God*.

Sabendo que algoritmos isotrópicos falham ao lidar com geometrias esticadas, o projeto implementou o **sOPTICS** (Ma et al., 2022). O sOPTICS se difere do OPTICS tradicional por substituir a métrica espacial padrão por uma função de distância adaptada. Ele introduz um fator de escala multiplicativo ($s_{los}$) exclusivamente para as medições da linha de visão, o que matematicamente encurta o eixo afetado e compensa o alongamento ilusório:

$$d = \sqrt{(u_x - v_x)^2 + (u_y - v_y)^2 + (s_{los} \cdot |u_z - v_z|)^2}$$

Neste cenário simulado, foi fundamental realizar a comparação computacional. Portanto, **os três algoritmos (DBSCAN, OPTICS e sOPTICS) foram utilizados** na base distorcida para observar explicitamente o colapso dos métodos tradicionais isotrópicos e o comportamento de resgate da métrica anisotrópica. 

Para extrair o melhor resultado do sOPTICS, utilizou-se o **Grid Search** (Busca em Grade). Esta é uma técnica exaustiva de otimização de hiperparâmetros que varre iterativamente todas as combinações possíveis dentro de um intervalo pré-determinado para encontrar a configuração ideal. O *Grid Search* foi aplicado para mapear a combinação perfeita entre o fator de contração astronômico ($s_{los}$), o raio de núcleo das galáxias e a sensibilidade de declive de densidade do agrupamento, maximizando o equilíbrio (F1-Score) entre precisão e recuperação dos agrupamentos.

<img width="493" height="255" alt="Captura de tela de 2026-06-18 23-52-11" src="https://github.com/user-attachments/assets/79e619c6-679d-4687-80d2-7f8fb8f57d38" />

> **Figura 1:** Comparação entre as coordenadas cartesianas isotrópicas originais do catálogo Millennium (esquerda) e o alongamento provocado pela simulação da distorção de redshift no eixo Z (direita).

### 2.3. Transição para o Universo Real: SDSS DR7 e *KD-Tree*
Com a lógica validada, o modelo progrediu para o processamento do **SDSS DR7** (Abazajian et al., 2009). O *Sloan Digital Sky Survey Data Release 7* é um dos mais profundos e completos levantamentos astronômicos reais, disponibilizando fotometria e espectroscopia (dados celestes como Ascensão Reta, Declinação e *redshift*) de milhões de objetos do universo observável. O módulo de pré-processamento empregou transformações trigonométricas via biblioteca *Astropy* (Astropy Collaboration et al., 2022) para converter esses dados celestes em uma malha cartesiana tridimensional.

A aplicação em larga escala no SDSS DR7 impõe desafios massivos de complexidade computacional. Por isso, utilizou-se a **KD-Tree** (Árvore K-Dimensional), uma estrutura de dados de particionamento de espaço. Ela foi aplicada especificamente na etapa de busca de vizinhança entre as galáxias, fragmentando o espaço de busca e reduzindo a complexidade de tempo quadrática $\mathcal{O}(n^2)$ para uma escala logarítmica $\mathcal{O}(n \log n)$. 

Contudo, a *KD-Tree* é estritamente desenhada para o espaço Euclidiano isotrópico, tornando-se incompatível com o cálculo dinâmico e assimétrico do sOPTICS. Como solução, adotou-se a **Aproximação de Céu Plano** (*Flat-Sky Approximation*), que assume que as linhas de visão para objetos próximos no espaço são paralelas. Sob essa premissa, o cálculo do fator $s_{los}$, que originalmente fazia parte da rotina algorítmica interna do sOPTICS a cada iteração de cálculo de distância, **foi retirado da métrica e antecipado para fazer o pré-processamento dos dados**. A coordenada profunda ($z$) de todas as galáxias foi escalonada diretamente na malha de entrada ($z' = s_{los} \cdot z$) antes mesmo da construção da árvore, viabilizando o uso da *KD-Tree* padrão sem corromper a mitigação geométrica do *Fingers of God*.

### 2.4. Validação Científica: O Gabarito NYU-VAGC
O passo final foi submeter as predições do modelo a um escrutínio contra o **NYU-VAGC** (Blanton et al., 2005). O *New York University Value-Added Galaxy Catalog* é uma ramificação processada e enriquecida do próprio SDSS. Ele foi utilizado como o nosso "gabarito científico" de validação (*ground truth*) porque, diferentemente dos dados brutos do SDSS, o catálogo da NYU já traz as galáxias agrupadas rigorosamente por cálculos de física observacional (como dispersão de velocidades e limite de halos gravitacionais estáveis). O cruzamento (*cross-match*) entre as predições do nosso *pipeline* analítico e a classificação do NYU permitiu atestar objetivamente os acertos e falhas topológicas do código desenvolvido.

### 2.5. Renderização e Visualização Tridimensional
Em conformidade com os objetivos delineados no escopo original do projeto de entregar um mapeamento acessível, o último módulo desenvolvido foi uma visualização tridimensional computacional (apoiada em ferramentas como *Plotly*/*PyVista*). O motor de renderização desenvolvido ingere a tabela final já classificada pelo sOPTICS e projeta as coordenadas em um ambiente 3D interativo. 

Esta ferramenta funciona aplicando uma taxonomia de cores baseada nos *IDs* gerados pelo agrupador. Ela destaca cromaticamente as delimitações dos filamentos e aglomerados capturados, permitindo rotação e ampliação (*zoom*), enquanto galáxias não agrupadas (o ruído de fundo cósmico) são renderizadas em tons neutros opacos. Essa visualização fornece uma validação qualitativa do isolamento das estruturas da teia cósmica.

---

## 3. Resultados

### 3.1. Resultados no Baseline e Dados Simulados (*Mock*)
No espaço Euclidiano ideal (Simulação do Milênio), os algoritmos desempenharam de maneira eficiente: o DBSCAN alcançou Pureza de 71,9% e Recuperação de 78,2%, seguido pelo OPTICS com Pureza de 61,0% e Recuperação de 73,2%. 

Contudo, sob o efeito do *Fingers of God* simulado (*Mock*), as métricas colapsaram. O DBSCAN isotrópico derrubou a Recuperação para 35,2%, enquanto o OPTICS resgatou apenas 46,8% das estruturas. Após a execução da rotina de otimização de *Grid Search* sobre a métrica corretiva do sOPTICS, determinou-se a configuração matemática ideal (fator astronômico $s_{los}=0.5$, $\xi=0.01$ e `min_samples`=5) que estabilizou e mitigou os danos provocados pelo alongamento da linha de visão. Embora a parametrização por Grid Search tenha estabilizado o modelo no espaço distorcido, os índices finais do sOPTICS otimizado (53,3% de Pureza e 58,2% de Recuperação) ficaram significativamente aquém das expectativas iniciais.

<img width="474" height="313" alt="Captura de tela de 2026-06-18 23-53-16" src="https://github.com/user-attachments/assets/f7ed787c-8a31-4491-8e80-29f3619e5db5" />

> **Figura 2:** Curva de varredura (*Grid Search*) demonstrando o ponto de equilíbrio empírico entre a pureza isolada e a recuperação conectada no espaço distorcido.

### 3.2. Resultados no Catálogo Real SDSS DR7
Aplicando o modelo otimizado aos dados observacionais reais com as referidas configurações matemáticas, o algoritmo sOPTICS integrado com Aproximação *Flat-Sky* segmentou a malha cósmica real isolando no espaço tridimensional **314 aglomerados densos**. 

O cruzamento exato com o gabarito validado do NYU obteve uma Recuperação (*Recall*) Média de 83,38%, em contrapartida a uma taxa de Pureza muito baixa (19,16%). A performance computacional resultou no processamento integral do catálogo em 14,1043 segundos em uma máquina convencional (Intel Core i7, 16GB RAM).

**Tabela 1: Métricas Históricas do Pipeline Algorítmico**

| Origem de Dados | Configuração do Algoritmo | Pureza (%) | Recuperação (%) |
| :--- | :--- | :---: | :---: |
| Ideal (Millennium) | DBSCAN Padrão | 71,9 | 78,2 |
| Ideal (Millennium) | OPTICS Padrão | 61,0 | 73,2 |
| Simulado (Mock Z) | DBSCAN Padrão (Isotrópico) | 74,4 | 35,2 |
| Simulado (Mock Z) | OPTICS Padrão (Isotrópico) | 63,8 | 46,8 |
| Simulado (Mock Z) | sOPTICS (Parâmetros Rígidos) | 67,7 | 38,0 |
| Simulado (Mock Z) | sOPTICS (Otimizado $s_{los}=0.5$) | 53,3 | 58,2 |
| **Real (SDSS DR7)** | **sOPTICS Flat-Sky Final** | **19,16** | **83,38** |

---

## 4. Discussão e Limitações da Abordagem
O arcabouço computacional alcançou resultados consideravelmente satisfatórios em seu núcleo estrutural. A viabilidade do *pipeline* determinístico foi comprovada pelo pequeno tempo de 14 segundos de processamento, provando que a reestruturação arquitetural que isolou a correção do Céu Plano manteve intacta a escalabilidade ($\mathcal{O}(n \log n)$) da árvore de busca. Cientificamente, o modelo obteve um grau de Recuperação robusto (83,38%), demonstrando a eficácia incontestável do algoritmo anisotrópico em reencontrar a imensa maioria dos núcleos de galáxias engolidos pela distorção do *redshift*.

Contudo, a metodologia possui lacunas de rigor scientifico devido a faltas de testes na fase do catálogo real. Primeiramente, as métricas puras do DBSCAN e do OPTICS não foram testadas na massa de dados do SDSS DR7, sendo comparadas apenas nas etapas simuladas. Em segundo lugar, o modelo rodou no SDSS DR7 se apropriando dos hiperparâmetros do *Grid Search* previamente encontrados nos dados sintéticos do *Mock Z*, sem a realização de um refinamento de grade nativo. Em terceiro lugar, o próprio sOPTICS não foi submetido a um teste direto no SDSS DR7 na ausência da Aproximação *Flat-Sky*, devido ao tamanho massivo do catálogo, que consumiria uma absurda quantidade de tempo de processamento, inviabilizando qualquer métrica real sobre a perda de informação causada pelo achatamento espacial pré-processado.

Importante destacar que essas omissões não provêm de inconsequente falta de consideração, mas consistem em erros metodológicos práticos diretamente relacionados à falta de tempo e à complexidade inflada do desenvolvimento, agravadas pela obtenção de resultados aquém do esperado. Conforme estipulado na proposta do projeto, a pesquisa focava em um pipeline computacional mínimo de 5 semanas. Quando os testes preliminares colapsaram no contato com o efeito *Fingers of God*, toda a janela temporal de validação precisou ser consumida para refatorar a estrutura *KD-Tree* via *Flat-Sky Approximation* com a adoção tardia do sOPTICS para que o modelo meramente compilasse em tempo computacional razoável no catálogo observacional. Esses resultados inesperados impuseram escolhas pragmáticas: sacrificar as exaustivas validações cruzadas finais para garantir a entrega funcional de um fluxo computacional minimamente adequado.

<img width="662" height="372" alt="Captura de tela de 2026-06-18 23-55-40" src="https://github.com/user-attachments/assets/e1e56789-5489-4127-a3b6-b18452111e7c" />

> **Figura 3:** Recorte tridimensional do renderizador gráfico desenvolvido, diferenciando aglomerados e filamentos coloridos do tecido de fundo cósmico (ruído espúrio).

---

## 5. Conclusão
A pesquisa cumpriu de maneira satisfatória o escopo delineado em sua proposta original: entregar, dentro do ciclo restrito de cinco semanas, um *pipeline* computacional open-source mínimo capaz de pré-processar catálogos astrofísicos massivos de CSV, aplicar mappings determinísticos de densidade, corrigir trigonométrica e matematicamente o viés astrofísico clássico e visualizar o universo renderizado.

No entanto, as fragilidades apontadas nas discussões fornecem o roteiro obrigatório para iterações futuras. O principal impeditivo do modelo funcional entregue revelou-se nas medianas Pureza e Recuperação resultantes da aplicação do sOPTICS no catálogo sintético (Mock) e na baixa Pureza resultante da aplicação do sOPTICS com Aproximação Céu Plano no SDSS DR7 (19,16%). Os verdadeiros motivos por trás de tais resultados insatisfatórios permanecem ainda incertos.

Caso o projeto seja continuado para o desenvolvimento de um *software* astronômico definitivo, os passos futuros deverão sanar as debilidades de rigor documentadas. Será imperativo executar baterias empíricas de *Grid Search* dedicadas integralmente ao banco observacional do SDSS DR7, testando também suas restrições sem a aproximação de Céu Plano. Ainda, como o mapeamento geométrico exibe o seu limite lógico pela interferência ruidosa, ajustes posteriores da pesquisa devem abandonar o purismo espacial delineado pelo pipeline mínimo atual e incorporar modelos auxiliares, para garantir um refino capaz de não apenas apontar os aglomerados cósmicos, mas confirmar que se tratam de fronteiras dinâmicas reais governadas pela mesma atração gravitacional.

---

## Referências Bibliográficas
* Abazajian, K. N., et al. *The Seventh Data Release of the Sloan Digital Sky Survey*. The Astrophysical Journal Supplement Series, 2009.
* Astropy Collaboration, et al. *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal, 935(2), 167, 2022.
* Bentley, J. L. *Multidimensional binary search trees used for associative searching*. Communications of the ACM, 18(9), 509-517, 1975.
* Blanton, M. R., et al. *New York University Value-Added Galaxy Catalog: A Galaxy Catalog Based on New Public Surveys*. The Astronomical Journal, 2005.
* Ester, M., Kriegel, H.-P., Sander, J., & Xu, X. *A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise*. KDD-96 Proceedings, 1996.
* Ma, H.-X., Takeuchi, T. T., Cooray, S., & Zhu, Y. *sOPTICS: a modified density-based clustering algorithm for galaxy cluster identification*. Monthly Notices of the Royal Astronomical Society, 2022.
* Springel, V., et al. *Simulations of the formation, evolution and clustering of galaxies and quasars*. Nature, 435(7042), 629-636, 2005.
