# Dashboard Interativo — Análise de E-commerce (Dash & Plotly)

Aplicação web interativa desenvolvida em Python como evolução da análise exploratória de e-commerce da formação **Profissão: Analista de Dados (EBAC)**. O dashboard processa a base `ecommerce_estatistica.csv`, aplica padronizações de qualidade de dados e disponibiliza **9 gráficos interativos** com filtro dinâmico por temporada, validação de hipóteses e resumo executivo.

## Estrutura do Projeto

```text
projeto3_ecommerce_dash/
├── dados/
│   └── ecommerce_estatistica.csv    # Base de dados utilizada
├── projeto3_ecommerce_dash_app.py   # Aplicação web Dash (limpeza, gráficos, layout e callbacks)
└── README.md                        # Documentação do projeto
```

## Tecnologias Utilizadas

- **Python 3**
- **Dash (`dash`, `dcc`, `html`, `Input`, `Output`)** — estruturação do layout web e interatividade por callbacks
- **Plotly Express** — gráficos interativos com tooltips personalizados (`hovertemplate` e `hover_data`)
- **Pandas** — leitura, limpeza de categorias, agregações e validação de hipóteses
- **NumPy & SciPy (`gaussian_kde`)** — cálculo da curva de densidade (KDE) travada a partir de R$ 0
- **Statsmodels** — cálculo das linhas de tendência linear (`trendline='ols'`)

## Tratamento de Dados e Recursos Interativos

- **Padronização de `Temporada`:** remoção de espaços, normalização para minúsculas, unificação de variações textuais em `todas as estações` e correção do registro `"2021"` para `não definido`.
- **Reclassificação comercial de `Gênero`:** consolidação de registros inconsistentes em 6 categorias claras (`Masculino Adulto`, `Feminino Adulto`, `Unissex`, `Masculino Infantil`, `Feminino Infantil` e `Outros`).
- **Filtro Dinâmico com Proteção:** seleção múltipla de temporadas em ordem intuitiva (`Primavera/verão`, `Outono/inverno`, `Todas as estações`, `Não definido`), com *fallback* automático que exibe o catálogo completo e um aviso caso o usuário limpe todos os itens.

## Gráficos e Seções do Dashboard

1. **Histograma:** Distribuição de frequência dos preços dos produtos.
2. **Dispersão:** Relação entre `Preço` e `Nota` com identificação de `Título` e `Marca` no hover.
3. **Mapa de Calor:** Matriz de correlação entre `Preço`, `Nota`, `N_Avaliações`, `Desconto` e `Qtd_Vendidos_Cod` (formatada com 2 casas decimais e tooltip em português).
4. **Barras por Temporada:** Volume de produtos cadastrados por estação.
5. **Pizza/Rosca por Gênero:** Participação percentual e contagem exata de produtos nas 6 categorias comerciais.
6. **Densidade (KDE):** Curva suavizada da distribuição de preços iniciando em R$ 0, evidenciando o comportamento bimodal.
7. **Regressão Linear:** Tendência entre `N_Avaliações` e `Qtd_Vendidos_Cod` (correlação de `0.91`).
   - **7.1. Análise de Sensibilidade:** Revalidação da reta removendo os 7 itens extremos de 50 mil vendas (correlação mantida em `0.90`).
8. **Validação de Hipótese (Kits):** Comparativo textual automático da presença de kits nas faixas de preço baixa, alta e no catálogo inteiro.
9. **Barras Empilhadas 100% (Temporada × Gênero):** Participação percentual de cada gênero no volume estimado de vendas (`Qtd_Vendidos_Cod`) em cada estação.

## Principais Insights

- **Preços bimodais e Kits:** Preços variam de R$ 25,63 a R$ 326,55. Kits representam **49,5%** do catálogo, com maior predominância na faixa alta (**64,3%** entre R$ 140 e R$ 180) contra **40,9%** na faixa baixa (R$ 65 a R$ 75).
- **Preço vs. Satisfação:** Correlação praticamente nula (`0.01`), indicando que produtos mais caros não recebem notas melhores.
- **Motor de Vendas:** Forte correlação positiva (`0.91`) entre `N_Avaliações` e `Qtd_Vendidos_Cod`, mantendo-se estável em `0.90` mesmo sem os 7 extremos de 50 mil vendas.
- **Sazonalidade por Gênero:** `Masculino Adulto` lidera o volume estimado de vendas em todas as temporadas (`100,0%` em *todas as estações*, `92,3%` em *primavera/verão*, `79,1%` em *não definido* e `61,5%` em *outono/inverno*), enquanto `Feminino Adulto` atinge sua maior participação em *outono/inverno* (`35,0%`).

## Como Executar o Projeto

1. Clone este repositório ou baixe os arquivos mantendo a pasta `dados/` no mesmo diretório do script.
2. Instale as dependências necessárias:
   ```bash
   pip install pandas plotly dash numpy scipy statsmodels
   ```
3. Execute a aplicação no terminal (ou pelo botão **Run** no PyCharm):
   ```bash
   python projeto3_ecommerce_dash_app.py
   ```
4. Acesse o dashboard no navegador pelo endereço:
   ```text
   [http://127.0.0.1:8050/](http://127.0.0.1:8050/)
   ```

---

## Autor

**João Paulo Ferreira**  
Estudante de Análise e Desenvolvimento de Sistemas (ADS) pela Gran Faculdade e Analista de Dados em formação pela EBAC.

- **GitHub:** [@paulloxuesheng](https://github.com/paulloxuesheng)