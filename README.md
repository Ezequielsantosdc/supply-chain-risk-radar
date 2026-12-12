# ⚡ Supply Chain Risk Radar

> Radar interativo e explicável para priorizar embarques que precisam de atenção.

[![Tests](https://github.com/Ezequielsantosdc/supply-chain-risk-radar/actions/workflows/tests.yml/badge.svg)](https://github.com/Ezequielsantosdc/supply-chain-risk-radar/actions)

O **Supply Chain Risk Radar** transforma uma planilha de embarques em uma fila de ação: mostra KPIs, destaca rotas críticas, permite filtrar por risco/status e exporta os embarques priorizados. Foi criado como projeto autoral de portfólio, com dados sintéticos e sem alegar uso em produção.

## Por que este projeto é útil

Dashboards frequentemente mostram muitos números, mas não deixam claro o que deve ser feito primeiro. Este projeto usa uma pontuação transparente para indicar quais embarques merecem investigação operacional.

### Funcionalidades

- Upload de CSV ou uso do dataset de demonstração;
- Score explicável de 0 a 100;
- Faixas de risco baixo, médio e alto;
- Filtros por status e risco;
- KPIs de volume, pontualidade, risco alto e risco médio;
- Gráficos interativos com Plotly;
- Exportação da fila filtrada para CSV;
- Validação automática de colunas;
- Testes unitários e workflow de CI.

## Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Abra `http://localhost:8501` no navegador.

## Formato do CSV

O arquivo precisa conter: `shipment_id`, `origin`, `destination`, `status`, `promised_date`, `delivery_date`, `distance_km`, `delay_days` e `temperature_excursion`.

## Como o score funciona

O score não usa uma caixa-preta: atraso soma 12 pontos por dia, excursão de temperatura soma 25, status `delayed` soma 20 e distância acima de 800 km soma 8. O resultado é limitado a 100.

| Score | Faixa | Interpretação |
|---:|---|---|
| 0–29 | Baixo | Acompanhar normalmente |
| 30–59 | Médio | Avaliar contexto e tendência |
| 60–100 | Alto | Priorizar investigação |

## Testes

```bash
pytest -q
```

## Próximas evoluções

- conexão opcional com uma API de tracking;
- alertas por e-mail ou webhook;
- calibração dos pesos por histórico real anonimizado;
- mapa geográfico por coordenadas;
- explicações por embarque e trilha de decisão.

## Aviso

O dataset incluído é sintético. Não envie informações pessoais, comerciais ou proprietárias sem anonimização e autorização adequada.

## Licença

MIT — veja `LICENSE`.
