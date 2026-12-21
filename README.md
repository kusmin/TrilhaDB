# TrilhaDB

Governança de bancos relacionais para pessoas e agentes de IA: catálogo de
esquemas, linhagem entre tabelas, auditoria estrutural e ferramentas no estilo
MCP (Model Context Protocol) sobre metadados — sem expor dados de negócio.

> **Nota honesta:** esta é a vitrine pública e curada do projeto. Ela traz um
> núcleo executável e demonstrável com dados fictícios. A implementação
> completa, com interface web, conectores adicionais e integrações, evolui em
> repositório privado. Nada aqui contém cliente, credencial, endpoint ou
> esquema real.

## O problema

Em sistemas que crescem por anos, o conhecimento sobre o banco se espalha:
ninguém sabe ao certo quais tabelas existem, como se relacionam, quais colunas
são chave, o que tem índice e o que virou risco estrutural. Agentes de IA
sofrem do mesmo problema — sem metadados confiáveis, eles chutam nomes de
tabelas e colunas.

O TrilhaDB trata o esquema como um ativo governável:

1. **Extrai** metadados (tabelas, colunas, chaves, índices, views, triggers).
2. **Cataloga** em um modelo único, independente do banco de origem.
3. **Relaciona** tabelas por chaves estrangeiras, formando a trilha/linhagem.
4. **Audita** riscos estruturais simples e objetivos.
5. **Expõe** consultas de metadados como ferramentas para agentes de IA,
   com respostas determinísticas e sem acesso a linhas de dados.

## Arquitetura

```text
Banco relacional
      │  introspecção de metadados (somente leitura)
      ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│  Extratores  │──▶│   Catálogo   │──▶│ Auditoria        │
│  por dialeto │   │  normalizado │   │ estrutural       │
└──────────────┘   └──────┬───────┘   └──────────────────┘
                          │
                 ┌────────▼─────────┐
                 │ Ferramentas MCP  │  list_tables, describe_table,
                 │ (metadados)      │  relationships, audit_schema…
                 └──────────────────┘
```

Decisões que guiam o desenho:

- **Metadados, não dados.** As ferramentas respondem sobre estrutura; nenhuma
  consulta retorna linhas de tabelas de negócio.
- **Somente leitura por padrão.** Extração nunca escreve no banco de origem.
- **Modelo normalizado.** Dialetos diferentes viram o mesmo catálogo, então
  auditoria e ferramentas não conhecem cada banco.
- **Sanitização de logs.** Connection strings, senhas e tokens são mascarados
  antes de qualquer registro (ver `src/trilhadb/redaction.py`).
- **Isolamento por workspace.** Catálogos de projetos diferentes não se misturam.

Detalhes em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Ferramentas de metadados (demonstração)

| Ferramenta | O que responde |
|---|---|
| `schema_summary` | Totais de tabelas, views, índices e relacionamentos |
| `list_tables` | Tabelas catalogadas |
| `describe_table` | Colunas, tipos, chaves e índices de uma tabela |
| `list_relationships` | Arestas de chave estrangeira (a trilha entre tabelas) |
| `find_columns` | Colunas cujo nome contém um termo |
| `audit_schema` | Achados estruturais: tabela sem PK, FK sem índice, etc. |

Na implementação completa, essas consultas são expostas por um servidor MCP
modular em plugins (banco de dados, varreduras de segurança, artefatos e
arquitetura), ao lado de catálogo OpenAPI e RAG sobre DDL — sempre sobre
metadados e documentação, nunca sobre dados de clientes.

## Como rodar localmente

Pré-requisito: Python 3.11+. A demonstração usa só a biblioteca padrão.

```bash
# 1. Criar o banco de exemplo (loja fictícia: clientes, pedidos, itens)
python3 - <<'PY'
import sqlite3, pathlib
sql = pathlib.Path("examples/sample_schema.sql").read_text()
sqlite3.connect("examples/sample.db").executescript(sql)
PY

# 2. Resumo, trilha de relacionamentos e auditoria
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db summary
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db relationships
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db audit
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db describe pedidos
```

## Testes

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Stack da implementação completa

Python/Flask/SQLAlchemy no backend, React/TypeScript no frontend, servidor
MCP modular, SQLite para desenvolvimento e PostgreSQL para produção,
observabilidade com `X-Request-ID`, probes de saúde e sanitização de logs,
testes automatizados com gate de cobertura e SAST.

## Roadmap

- Extratores adicionais de dialetos relacionais
- Exportação do catálogo em OpenAPI e Markdown
- Diff de esquemas entre ambientes
- Regras de auditoria configuráveis por workspace

---

Projeto pessoal de engenharia de software. Sem cliente, sem dado real e sem
métrica inventada: o que está aqui roda com os comandos acima.
