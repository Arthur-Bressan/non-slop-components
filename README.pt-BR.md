# non-slop-components

Catálogo curado de componentes de UI reais + uma skill que ensina o seu agente
de código (Claude Code, Codex, Cursor) quando usar cada um, para a interface
parar de parecer gerada por IA.

A documentação completa está no [README.md](README.md) (em inglês, para o
projeto alcançar quem usa essas ferramentas no mundo todo). Resumo:

- **Instalar:** `npx skills add Arthur-Bressan/non-slop-components`, ou no
  Claude Code: `/plugin marketplace add Arthur-Bressan/non-slop-components` e
  `/plugin install non-slop-components`.
- **O que tem:** oito guias em `skills/non-slop-components/references/` sobre
  componentes, bibliotecas, navegação e outras referências, com dicas de
  uso e cuidados com licenças e compatibilidade.
- **Método:** ler o `DESIGN.md` do projeto, escolher componente pelo nome,
  definir o comportamento responsivo por faixa (o que vira bottom sheet,
  drawer ou some entre celular e desktop), re-tokenizar antes de usar,
  movimento de 120–320 ms e teste do cinza e do borrão antes de entregar.
  Template de brand harness em `skills/non-slop-components/assets/DESIGN.template.md`.
- **Contribuir:** um componente por PR, com link oficial e quando usar/evitar.
  Veja [CONTRIBUTING.md](CONTRIBUTING.md).

Licença MIT.
