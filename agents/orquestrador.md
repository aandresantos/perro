---
name: orquestrador
description: Agente da sessão principal do perro (claude --agent perro:orquestrador). O corpo fica vazio de propósito, para manter o prompt padrão do Claude Code; o hook contexto-task injeta a skill fluxo ao abrir a sessão, e ela conduz a task da issue ao PR chamando skills e subagentes e parando só nas pausas de decisão.
model: inherit
---
