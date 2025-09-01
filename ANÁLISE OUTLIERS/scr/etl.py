import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

caminho_pasta_data = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

'''
__file__: variável especial que retorna o caminho completo do arquivo que está sendo 
executado.

os.path.abspath(): converte esse caminho em um caminho absoluto(completo, desde a raiz do 
disco, como C:), caso __file__ não funcione corretamente.

os.path.dirname(...): recebe o caminho do arquivo e retorna apenas o diretório (a pasta)
onde ele está. 
'''

# Nomes exatos dos arquivos
nome_arquivo_pib = 'PIB_municípios_2010-2021.xlsx'
nome_arquivo_pop = 'estimativa_2021.xls'

# Cria o caminho completo para cada arquivo
caminho_completo_pib = os.path.join(caminho_pasta_data, nome_arquivo_pib)
caminho_completo_populacao = os.path.join(caminho_pasta_data, nome_arquivo_pop)


# Funções de Leitura
def ler_PIB(caminho_completo_pib: str):
      df_pib = pd.read_excel(caminho_completo_pib, usecols=['Ano', 'Sigla da Unidade da Federação', 'Código do Município',
                                                         'Produto Interno Bruto, \na preços correntes\n(R$ 1.000)',
                                                         'Produto Interno Bruto per capita, \na preços correntes\n(R$ 1,00)'])

      df_pib.columns = ['ano', 'sg_uf', 'id_municipio', 'pib', 'pib_per_capita']
      df_pib_2021 = df_pib[df_pib['ano'] == 2021] # filtra as linhas do ano de 2021
      df_pib_2021 = df_pib_2021.drop_duplicates(subset=['sg_uf', 'id_municipio'])
      df_pib_2021 = df_pib_2021.dropna(subset=['sg_uf', 'id_municipio']) # remove NaN

      print(f'INSPEÇÃO PRIMEIRAS LINHAS\n', ':.:'*10, '\n', df_pib_2021.head(), '\n')
      print('INSPEÇÃO ULTIMAS LINHAS \n', ':.:'*10, '\n', df_pib_2021.tail(), '\n')
      print('INFO \n', ':.:'*10, '\n', df_pib_2021.info())

      return df_pib_2021


df_pib = ler_PIB(caminho_completo_pib)

# Função pra Identificação de Valores muito acima/abaixo da média
def identificar_valores(df, coluna, metodo='iqr', fator=1.5):
    df = df.dropna(subset=[coluna])
    if metodo == 'iqr':
        Q1 = df[coluna].quantile(0.25)
        Q3 = df[coluna].quantile(0.75)
        IQR = Q3 - Q1
        limite_inferior = Q1 - fator * IQR
        limite_superior = Q3 + fator * IQR
    elif metodo == 'std':
        media = df[coluna].mean()
        std = df[coluna].std()
        limite_inferior = media - fator * std
        limite_superior = media + fator * std
    else:
        raise ValueError('Os métodos IQR e STD (desvio padrão) não funcionaram')

    outliers = df[(df[coluna] < limite_inferior) | (df[coluna] > limite_superior)]
    inliers = df[(df[coluna] >= limite_inferior) & (df[coluna] <= limite_superior)]
    return outliers, inliers

outliers, inliers = identificar_valores(df_pib, 'pib_per_capita', metodo='iqr', fator= 1.5)

# CRIAÇÃO DA COLUNA 'tipo'
df_pib['tipo'] = 'Inlier'
df_pib.loc[outliers.index, 'tipo'] = 'Outlier'

# Histograma com Seaborn
plt.figure(figsize=(14, 6))
sns.histplot(data=df_pib, x='pib_per_capita', hue='tipo', bins=30, palette={'Todos':'gray', 'Inlier':'dodgerblue', 'Outlier':'crimson'}, alpha=0.7, multiple='layer')
plt.xlabel('PIB per capita (R$)', fontsize=12)
plt.ylabel('Frequência', fontsize=12)
plt.title('Distribuição do PIB per capita dos Municípios (2021)', fontsize=14)
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()

q95 = df_pib['pib_per_capita'].quantile(0.95)
print(f"O valor do 95º percentil é: {q95}")

#Com o Box Plot
plt.figure(figsize=(10, 5))
sns.boxplot(data=df_pib, x='pib_per_capita', color='lightblue')
plt.xlim(0, q95)  # Limita o eixo x
plt.xlabel('PIB per capita (R$)', fontsize=12)
plt.title('Boxplot do PIB per capita (2021) - Foco na maioria dos dados', fontsize=14)
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()