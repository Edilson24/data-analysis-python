# Analitica Logistica — Trabalho II CSI 2026

Aplicacao desktop em Python para demonstrar o processamento de pedidos, KPIs de
armazem e previsao de procura, com interface em CustomTkinter e arquitetura MVC.
Os dados do Excel sao inteiramente ficticios e destinam-se a fins academicos.

## Executar no PyCharm

1. Abra este diretorio como projeto e selecione o interpretador Python do ambiente
   virtual `.venv` (Python 3.10 ou superior).
2. No terminal do PyCharm, instale as dependencias:

   ```text
   python -m pip install -r requirements.txt
   ```

3. Gere novamente os dados ficticios, se necessario:

   ```text
   python -m scripts.gerar_dados
   ```

4. Execute `main.py`.

## Funcionalidades

- **Dashboard:** cinco KPIs calculados a partir da folha `Pedidos` e grafico mensal
  da procura.
- **Pedidos:** consulta dos pedidos ficticios registados no Excel.
- **Previsao:** regressao linear com codificacao do produto e sazonalidade mensal,
  divisao treino/teste e avaliacao pelo Erro Medio Absoluto (MAE).
- **Seguranca e etica:** exercicio de mesa sobre indisponibilidade do WMS, impactos
  CID e resposta defensiva. Nao executa ataques nem altera sistemas.
- **Tema:** alternancia entre aparencia escura e clara.

## Dados e KPIs

O ficheiro `dados_fic.xlsx` contem as folhas `Pedidos` (216 registos) e
`Dicionario`. A previsao agrega as quantidades por produto e mes. Os KPIs sao:

| Indicador | Calculo |
|---|---|
| Tempo medio de entrega | Media de `Tempo_de_Entrega_h` |
| Pedidos perfeitos | Pedidos perfeitos / total de pedidos |
| Entregas no prazo | Entregas no prazo / total de pedidos |
| Ocupacao do armazem | Stock registado / capacidade total |
| Custo medio por envio | Media de `Custo_Envio_MZN` |

## Estrutura MVC

`app/models` contem o modelo de dominio; `app/views` apresenta a interface;
`app/controllers` coordena os pedidos da interface; `app/services` implementa
as regras de KPI e Machine Learning; `app/repositories` valida e carrega o Excel.
O script `scripts/gerar_dados.py` cria o conjunto sintetico de aprendizagem.

## Testes

Execute os testes de analitica com `python -m unittest discover -s tests`.

## Dashboard do Power BI

O script `scripts/montar_dashboard_pbix.py` cria uma copia do PBIX com uma
dashboard azul e branca, incluindo filtros por regiao, produto e prioridade,
cinco KPIs, graficos de procura e prioridade e uma tabela de pedidos:

```text
python -m scripts.montar_dashboard_pbix
```

O original `power_bi_analise_de_dados.pbix` e preservado; o resultado e gravado
em `power_bi_analise_de_dados_dashboard.pbix`. Abra o resultado no Power BI
Desktop para validar a renderizacao e atualizar a fonte caso o Power BI solicite.
O pacote conserva a versao Power BI do ficheiro original e nao copia os
`SecurityBindings` criptografados do original, que ficam obsoletos quando o
conteudo do relatorio e alterado.

## Jupyter e diagramas

Embora o projecto principal tenha uma interface desktop em PyCharm,
recomenda-se usar o Jupyter para a analise exploratoria e a demonstracao dos
resultados. A estrutura modular continua valida, mas as celulas do notebook
permitem executar a mesma logica de KPI, previsao e visualizacao de dados sem
dependencia de interface grafica.

### Executar localmente em Jupyter

1. Abra o PowerShell na pasta do projeto.
2. Crie um ambiente virtual, se necessario:

   ```text
   python -m venv .venv
   ```

3. Instale as dependencias:

   ```text
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m pip install notebook jupyterlab
   ```

4. Inicie o JupyterLab a partir da pasta principal do projecto:

   ```text
   .\.venv\Scripts\jupyter-lab.exe
   ```

5. O navegador abrirá o servidor local. Abra `notebooks/analise_logistica_jupyter.ipynb`
   e escolha **Executar > Executar todas as células**.

O JupyterLab corre no seu computador e normalmente abre um endereço local como
`http://localhost:8888/lab`. Mantenha o endereço de ligação e o token de acesso
privados; não exponha o servidor à Internet nem desactive a autenticação.

O notebook é preparado para apresentação: mostra os indicadores, gráficos de
exploração e uma previsão de procura com regressão linear e avaliação MAE. Usa
`OrderRepository` e `AnalyticsService`, as mesmas classes da aplicação, e
localiza automaticamente a pasta do projecto. A previsão é didáctica: a base
tem poucos dados mensais e a avaliação é aleatória, por isso não constitui uma
previsão operacional.

### Alternativa para ambiente web

Se quiser trabalhar sem instalar o Jupyter localmente, e possivel abrir o
notebook em qualquer ambiente de Python web que suporte `.ipynb` (por exemplo,
JupyterLab ou um ambiente universitario). O mais simples para entrega ao cliente
continua a ser manter a pasta `notebooks` e o ficheiro `dados_fic.xlsx` juntos.

### Diagramas em draw.io

Os diagramas importaveis na pasta `docs/diagramas` podem ser abertos no draw.io
ou no site https://app.diagrams.net sem necessidade de conta:

- `fluxo_processo_pedidos.drawio` — rececao e validacao do pedido, verificacao de
  stock, tratamento de indisponibilidade, classificacao urgente/expresso ou
  normal, envio ao WMS e separacao da mercadoria.
- `comunicacao_pedidos_wms.drawio` — sistemas envolvidos e mensagens de pedido,
  consulta/reserva de stock, ordem de picking, resposta do WMS e atualizacao ao
  cliente.
- `fluxo_dashboard_power_bi.drawio` — fluxo desde a importacao do Excel no Power
  BI Desktop ate ao modelo, KPIs, visuais e validacao/entrega do PBIX.
