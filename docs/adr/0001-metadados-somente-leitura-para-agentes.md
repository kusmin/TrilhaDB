# ADR 0001 — Governança de metadados somente leitura para agentes de IA

- **Status:** aceito
- **Data:** 2026-12-24

## Contexto

Agentes de IA que trabalham com bancos relacionais precisam de contexto de
esquema: quais tabelas existem, como se relacionam, onde estão as chaves e
os índices. Sem esse contexto, o agente alucina nomes de tabelas e colunas.

A saída fácil — dar ao agente uma conexão com o banco — mistura duas coisas
muito diferentes: conhecer a **estrutura** e acessar os **dados**. Quem só
precisa responder "como `pedidos` se relaciona com `clientes`?" não precisa
ler nenhuma linha de `pedidos`, e não deveria conseguir escrever nada.

Ao mesmo tempo, metadado também é sensível: nome de tabela revela domínio,
connection string revela infraestrutura, e log descuidado vaza credencial.
Governança precisa valer para o próprio catálogo, não só para os dados.

## Decisão

1. **Metadados, não dados.** As ferramentas expostas a agentes respondem
   apenas sobre estrutura: tabelas, colunas, tipos, chaves, índices, views,
   triggers e relacionamentos. Nenhuma ferramenta retorna linhas de tabelas
   de negócio.
2. **Somente leitura por padrão.** A extração conecta em modo somente
   leitura e nunca executa escrita no banco de origem. Governança não pode
   virar vetor de escrita.
3. **Catálogo normalizado como fronteira.** Extratores por dialeto convertem
   o dicionário de dados em um modelo único. Auditoria e ferramentas operam
   só sobre esse catálogo — nunca voltam ao banco para buscar dados.
4. **Respostas determinísticas.** Ferramenta de metadados retorna o catálogo,
   não uma interpretação. Quem interpreta é o agente ou a pessoa; tabela
   desconhecida é erro explícito, não chute.
5. **Segredo mascarado na origem.** Connection strings, senhas e tokens são
   sanitizados antes de qualquer log ou persistência.
6. **Isolamento por workspace.** Catálogos de projetos diferentes não se
   misturam, e cada consulta enxerga apenas o workspace autorizado.

## Consequências

- Um agente consegue raciocinar sobre o esquema sem que dado de negócio
  atravesse a fronteira — o risco de vazamento cai para o nível do metadado.
- Perguntas sobre conteúdo ("quantos pedidos ontem?") ficam fora de escopo
  por desenho; quem precisa delas usa outra ferramenta, com outra governança.
- A auditoria estrutural (tabela sem chave primária, FK sem índice) roda
  sobre o catálogo, então funciona igual para qualquer dialeto extraído.
- O custo é manter extratores por dialeto e aceitar que o catálogo é uma
  fotografia: ele reflete o esquema no momento da extração, não em tempo real.

## Alternativas consideradas

- **Conexão direta do agente ao banco:** simples, mas expõe dados e escrita
  para resolver um problema de estrutura. Rejeitada.
- **Documentação manual do esquema:** envelhece rápido e não é consultável
  por ferramenta. Rejeitada como fonte única.
- **Dump completo de DDL para o agente:** entrega estrutura, mas sem modelo
  normalizado, sem auditoria e com risco de vazar comentários e defaults
  sensíveis. O catálogo governado é a versão tratada dessa ideia.
