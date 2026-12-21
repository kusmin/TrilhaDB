# Arquitetura — TrilhaDB

## Contexto

Times e agentes de IA precisam responder perguntas sobre um banco relacional
sem acesso irrestrito a ele: quais tabelas existem, como se relacionam, onde
estão os riscos estruturais. O TrilhaDB separa **metadados** de **dados** e
expõe só os primeiros, de forma governada.

## Componentes

| Componente | Responsabilidade |
|---|---|
| Extratores | Ler metadados de um dialeto (somente leitura) e normalizar |
| Catálogo | Modelo único: tabelas, colunas, chaves, índices, views, triggers |
| Linhagem | Grafo de relacionamentos por chave estrangeira |
| Auditoria | Regras estruturais objetivas sobre o catálogo |
| Ferramentas MCP | Consultas determinísticas de metadados para agentes |
| Sanitização | Mascarar segredos em logs e mensagens de erro |

## Fluxo

1. Um extrator conecta em modo somente leitura e lê o dicionário de dados.
2. O resultado vira um catálogo normalizado, versionável e comparável.
3. Auditoria e ferramentas operam apenas sobre o catálogo — nunca voltam ao
   banco para buscar linhas de negócio.
4. Cada workspace guarda seus próprios catálogos, isolados dos demais.

## Decisões

- **Somente leitura por padrão:** governança não pode virar vetor de escrita.
- **Respostas determinísticas:** ferramenta de metadados retorna o catálogo,
  não uma interpretação; quem interpreta é o agente ou a pessoa.
- **Sem segredo em log:** connection strings e tokens são mascarados na
  origem, antes de qualquer persistência de log.
- **Demonstração honesta:** a vitrine pública roda com esquema fictício e
  biblioteca padrão; conectores e interface completos ficam no projeto
  privado até estarem prontos para publicação curada.
