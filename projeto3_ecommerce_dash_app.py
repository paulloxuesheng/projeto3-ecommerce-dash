import pandas as pd
import plotly.express as px
import numpy as np
from scipy.stats import gaussian_kde
from dash import Dash, dcc, html, Input, Output

df = pd.read_csv('dados/ecommerce_estatistica.csv')

# Padronização de variações de texto na coluna Temporada e correção do registro '2021'
df['Temporada'] = df['Temporada'].str.strip().str.lower()

mapa_temporada = {
    'primavera-verão outono-inverno': 'todas as estações',
    'primavera-verão - outono-inverno': 'todas as estações',
    'primavera/verão/outono/inverno': 'todas as estações',
    'todas as estaçoes': 'todas as estações',
    '2021': 'não definido'
}
df['Temporada'] = df['Temporada'].replace(mapa_temporada)

# Padronização da coluna Gênero em categorias comerciais claras
mapa_genero = {
    'Masculino': 'Masculino Adulto',
    'Feminino': 'Feminino Adulto',
    'Meninos': 'Masculino Infantil',
    'Meninas': 'Feminino Infantil',
    'Sem gênero': 'Unissex',
    'Unissex': 'Unissex',
    'Sem gênero infantil': 'Outros',
    'Bebês': 'Outros',
    'roupa para gordinha pluss P ao 52': 'Outros'
}
df['Gênero'] = df['Gênero'].replace(mapa_genero)


def cria_grafico(df):
    """Gera os gráficos interativos de análise do catálogo de e-commerce."""

    # 1. Histograma: analisa a concentração das faixas de preço
    fig1 = px.histogram(df, x='Preço', nbins=20, title='Distribuição de Preços')
    fig1.update_layout(
        xaxis_title='Preço (R$)',
        yaxis_title='Quantidade de Produtos'
    )

    # 2. Dispersão: verifica se produtos mais caros recebem notas maiores
    fig2 = px.scatter(df, x='Preço', y='Nota', hover_data=['Título', 'Marca'], title='Relação entre Preço e Nota')
    fig2.update_layout(
        xaxis_title='Preço (R$)',
        yaxis_title='Nota Média'
    )

    # Calcular a Tabela de Correlação
    # 3. Mapa de calor: mede a correlação apenas entre variáveis numéricas
    df_corr = df[['Preço', 'Nota', 'N_Avaliações', 'Desconto', 'Qtd_Vendidos_Cod']].corr()
    fig3 = px.imshow(
        df_corr,
        text_auto='.2f',
        aspect='auto',
        color_continuous_scale='RdBu',
        title='Mapa de Calor - Correlação entre Variáveis Numéricas'
    )

    fig3.update_traces(hovertemplate='<b>%{x} x %{y}</b><br>Correlação: %{z:.2f}<extra></extra>')

    # 4. Barras: contabiliza o volume de produtos cadastrados por temporada
    contagem_temporada = df['Temporada'].value_counts().reset_index()
    fig4 = px.bar(contagem_temporada, x='Temporada', y='count', color='Temporada',
                  title='Quantidade de Produtos por Temporada')
    fig4.update_layout(
        xaxis_title='Temporada',
        yaxis_title='Quantidade de Produtos'
    )

    # 5. Pizza/Rosca: distribuição percentual de produtos por gênero
    contagem_genero = df['Gênero'].value_counts()
    fig5 = px.pie(
        names=contagem_genero.index,
        values=contagem_genero.values,
        hole=0.3,
        title='Distribuição de Produtos por Gênero'
    )
    fig5.update_traces(
        hovertemplate='<b>%{label}</b><br>Quantidade: %{value} produtos<br>Participação: %{percent}<extra></extra>'
    )
    fig5.update_layout(legend_title='Gênero')

    # 6. Densidade (KDE): calcula a curva suavizada dos preços a partir de R$ 0
    precos = df['Preço'].dropna()
    kde = gaussian_kde(precos)
    x_vals = np.linspace(0, precos.max(), 200)
    y_vals = kde(x_vals)

    fig6 = px.area(
        x=x_vals,
        y=y_vals,
        title='Densidade de Preços dos Produtos',
        color_discrete_sequence=['#863e9c']
    )
    fig6.update_layout(
        xaxis_title='Preço (R$)',
        yaxis_title='Densidade',
        showlegend=False
    )

    fig6.update_xaxes(
        range=[0, df['Preço'].max()])  # Para travar o eixo horizontal e começar no 0 e ir até o maior preço da tabela.

    # 7. Regressão linear: avalia a tendência entre o número de avaliações e o volume estimado de vendas
    fig7 = px.scatter(
        df,
        x='N_Avaliações',
        y='Qtd_Vendidos_Cod',
        trendline='ols',
        trendline_color_override='#278f65',
        color_discrete_sequence=['#34c289'],
        opacity=0.5,
        hover_data=['Título', 'Marca'],
        title='Regressão: Número de Avaliações vs. Quantidade Vendida')  # hover_data para ver qual produto é cada ponto ao passar o mouse
    fig7.update_layout(
        xaxis_title='Número de Avaliações',
        yaxis_title='Quantidade Vendida (Estimada)'
    )

    # 8. Análise de sensibilidade: remove os 7 extremos de 50 mil vendas para validar a estabilidade da reta
    df_sem_50k = df[df['Qtd_Vendidos_Cod'] < 50000]
    fig8 = px.scatter(
        df_sem_50k,
        x='N_Avaliações',
        y='Qtd_Vendidos_Cod',
        trendline='ols',
        trendline_color_override='#278f65',
        color_discrete_sequence=['#34c289'],
        opacity=0.5,
        hover_data=['Título', 'Marca'],
        title='Regressão: Avaliações vs Quantidade Vendida (Sem itens de 50 mil)'
    )
    fig8.update_layout(
        xaxis_title='Número de Avaliações',
        yaxis_title='Quantidade Vendida (Estimada)'
    )

    # 9. Cruzamento Temporada x Gênero: participação percentual nas vendas estimadas
    vendas_temp_gen = df.groupby(['Temporada', 'Gênero'], as_index=False)['Qtd_Vendidos_Cod'].sum()

    # Calcula o percentual de cada gênero dentro da sua respectiva temporada
    total_por_temporada = vendas_temp_gen.groupby('Temporada')['Qtd_Vendidos_Cod'].transform('sum')
    vendas_temp_gen['Percentual'] = (vendas_temp_gen['Qtd_Vendidos_Cod'] / total_por_temporada) * 100

    fig9 = px.bar(
        vendas_temp_gen,
        x='Temporada',
        y='Percentual',
        color='Gênero',
        barmode='stack',
        text=vendas_temp_gen['Percentual'].round(1).astype(str) + '%',
        title='Participação nas Vendas por Gênero em cada Temporada (%)',
        hover_data={'Qtd_Vendidos_Cod': True, 'Percentual': ':.1f'},
        category_orders={'Temporada': ['primavera/verão', 'outono/inverno', 'todas as estações', 'não definido']}
    )
    fig9.update_layout(
        xaxis_title='Temporada',
        yaxis_title='Participação nas Vendas (%)',
        legend_title='Gênero'
    )

    return fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9


def valida_kits(df):
    """Calcula a participação de kits nas duas faixas de preço e no catálogo inteiro."""

    df_kits = df.copy()
    df_kits['Eh_Kit'] = df_kits['Título'].str.contains('Kit', case=False, na=False)
    faixa_baixa = df_kits[(df_kits['Preço'] >= 65) & (df_kits['Preço'] <= 75)]
    faixa_alta = df_kits[(df_kits['Preço'] >= 140) & (df_kits['Preço'] <= 180)]

    texto_baixa = f"Faixa R$ 65 a R$ 75 -> Total: {len(faixa_baixa)} produtos | kits: {faixa_baixa['Eh_Kit'].sum()} ({faixa_baixa['Eh_Kit'].mean() * 100:.1f}%)"
    texto_alta = f"Faixa R$ 140 a R$ 180 -> Total: {len(faixa_alta)} produtos | kits: {faixa_alta['Eh_Kit'].sum()} ({faixa_alta['Eh_Kit'].mean() * 100:.1f}%)"
    texto_total = f"Catálogo inteiro -> Total: {len(df_kits)} produtos | Kits: {df_kits['Eh_Kit'].sum()} ({df_kits['Eh_Kit'].mean() * 100:.1f}%)"

    return texto_baixa, texto_alta, texto_total


def cria_app(df):
    """Cria e estrutura o layout da aplicação web Dash."""
    app = Dash(__name__)

    # Preparar as opções do filtro interativo usando as temporadas únicas da base.
    # 1. Pega apenas as temporadas que existem na base (sem nulos)
    temporadas_existentes = df['Temporada'].dropna().unique()

    # 2. Define a ordem fixa desejada e mantém apenas as que existem na base
    ordem_temporadas = [
        'primavera/verão',
        'outono/inverno',
        'todas as estações',
        'não definido'
    ]
    lista_temporadas = [t for t in ordem_temporadas if t in temporadas_existentes]

    opcoes_temporada = [{'label': temp.capitalize(), 'value': temp} for temp in lista_temporadas]

    # Calcula os textos da validação de Kits para exibir na tela
    texto_baixa, texto_alta, texto_total = valida_kits(df)

    app.layout = html.Div([
        html.H1('Dashboard Interativo - Análise de E-commerce'),
        html.P('Explore os 9 gráficos do catálogo filtrando por temporada abaixo.'),

        # Filtro interativo (Dropdown com seleção múltipla)
        html.Label('Filtrar por Temporada:'),
        dcc.Dropdown(
            id='filtro-temporada',
            options=opcoes_temporada,
            value=list(lista_temporadas),
            multi=True
        ),
        html.Div(id='aviso_filtro', style={'color': '#d9534f', 'marginTop': '8px', 'fontWeight': 'bold'}),

        # Seção dos 9 gráficos (cada um com seu título H2 e um ID único)
        html.H2('1. Distribuição de Preços (Histograma)'),
        dcc.Graph(id='grafico-1'),

        html.H2('2. Relação entre Preço e Nota (Dispersão)'),
        dcc.Graph(id='grafico-2'),

        html.H2('3. Mapa de Calor - Correlação entre Variáveis Numéricas'),
        dcc.Graph(id='grafico-3'),

        html.H2('4. Quantidade de Produtos por Temporada (Barras)'),
        dcc.Graph(id='grafico-4'),

        html.H2('5. Distribuição de Produtos por Gênero (Pizza/Rosca)'),
        dcc.Graph(id='grafico-5'),

        html.H2('6. Densidade de Preços dos Produtos (KDE)'),
        dcc.Graph(id='grafico-6'),

        html.H2('7. Regressão Linear - Avaliações vs. Quantidade'),
        dcc.Graph(id='grafico-7'),

        html.H2('7.1. Análise de Sensibilidade (Sem itens de 50 mil vendas)'),
        dcc.Graph(id='grafico-8'),

        # Seção 8: Validação de Hipótese dos Kits
        html.H2('8. Validação de Hipótese - Presença de "Kits" por Faixa de Preço'),
        html.P(texto_baixa),
        html.P(texto_alta),
        html.P(texto_total),

        html.H2('9. Participação nas Vendas por Gênero em Cada Temporada (%)'),
        dcc.Graph(id='grafico-9'),

        # Seção Final: Conclusão e Principais Insights
        html.H2('Conclusão e Principais Insights da Análise'),
        html.Ul([
            html.Li(
                'Estrutura de Preços e Kits: Preços variam de R$ 25,63 a R$ 326,55 (distribuição bimodal). Kits representam 49,5% do catálogo, com predominância de 64,3% na faixa alta (R$ 140 a R$ 180) contra 40,9% na faixa baixa (R$ 65 a R$ 75).'),
            html.Li(
                'Preço vs. Satisfação: Correlação praticamente nula (0,01), indicando que produtos mais caros não recebem notas melhores.'),
            html.Li(
                'Motor de Vendas: Forte correlação positiva (0,91) entre N_Avaliações e Qtd_Vendidos_Cod, mantendo-se estável em 0,90 mesmo sem os 7 extremos de 50 mil vendas.'),
            html.Li(
                'Perfil do Catálogo: Concentração em Primavera/Verão e Outono/Inverno, com oportunidade de melhoria cadastral nos itens sem temporada definida. Masculino e Feminino somam mais de 82% do catálogo.'),
            html.Li(
                'Sazonalidade por Gênero: O cruzamento entre temporada e público permite identificar qual gênero concentra o maior volume estimado de vendas em cada estação do ano.')
        ])
    ])

    return app


# Execução da aplicação e configuração da interatividade
if __name__ == '__main__':
    app = cria_app(df)


    @app.callback([
        Output('aviso_filtro', 'children'),
        Output('grafico-1', 'figure'),
        Output('grafico-2', 'figure'),
        Output('grafico-3', 'figure'),
        Output('grafico-4', 'figure'),
        Output('grafico-5', 'figure'),
        Output('grafico-6', 'figure'),
        Output('grafico-7', 'figure'),
        Output('grafico-8', 'figure'),
        Output('grafico-9', 'figure'),
    ],
        [Input('filtro-temporada', 'value')]
    )
    def atualiza_grafico(temporadas_selecionadas):
        """Filtra o DataFrame pelas temporadas escolhidas e atualiza o aviso e os 9 gráficos."""
        # Proteção: Se o usuário limpar o filtro inteiro, mantém a base completa para não quebrar os gráficos.
        if not temporadas_selecionadas:
            filtro_df = df
            aviso = 'Nenhuma temporada selecionada - exibindo o catálogo completo. Escolha pelo menos 1 item para filtrar.'
        else:
            filtro_df = df[df['Temporada'].isin(temporadas_selecionadas)]
            aviso = ''

        fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9 = cria_grafico(filtro_df)
        return aviso, fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9


    app.run(debug=True, port=8050)
