# Pasta de Prompts

Esta pasta contém os prompts de sistema utilizados pela aplicação AG Analista.

## Estrutura

- `default_system.md` - Prompt de sistema padrão para o chatbot
- `analista.md` - Prompt específico para análise de campanhas
- `monitor.md` - Prompt para monitoramento de campanhas

## Como usar

### Prompts de Sistema
Os prompts de sistema são carregados automaticamente pela aplicação e definem o comportamento base do assistente de IA.

### Prompts Personalizados do Usuário
Para prompts digitados pelo usuário, recomendamos armazenar em:

1. **Banco de dados** (recomendado):
   - Tabela `user_prompts` com campos: `id`, `user_id`, `title`, `content`, `created_at`, `updated_at`
   - Permite versionamento, compartilhamento e backup automático

2. **Arquivo local** (alternativa):
   - `data/user_prompts/` - pasta para prompts personalizados por usuário
   - Formato: `{user_id}_{prompt_name}.md`

## Boas práticas

- Use markdown para formatação
- Mantenha prompts concisos mas específicos
- Inclua exemplos quando necessário
- Documente o propósito de cada prompt
- Versione alterações importantes