# Projeto Selic: API → Python → PostgreSQL → Power BI

Pipeline completo usando dados do Banco Central (SGS):

- Extração via API pública (BCB)
- Transformação com Python + Pandas
- Carga no PostgreSQL (dimensão e fato, com UPSERT)
- Dashboard no Power BI conectado ao banco

## Tecnologias
- Python (requests, pandas, sqlalchemy, psycopg2, python-dotenv)
- PostgreSQL 18
- Power BI Desktop

## Estrutura
- `scripts/etl_bcb.py` — ETL da Selic
- `sql/create_tables.sql` — criação das tabelas
- `dashboard/` — arquivo `.pbix` do dashboard

## Como rodar (local)
1. Criar o banco no PostgreSQL (ex: `mlb_market`)
2. Rodar `sql/create_tables.sql`
3. Criar um arquivo `.env` na raiz (não vai para o GitHub):
