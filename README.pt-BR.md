# non-slop-components

**Um catálogo curado de componentes de UI reais — e uma skill que ensina o seu agente de código quando usar cada um — para a interface parar de parecer feita por IA.**

Agentes de código constroem telas bem e têm gosto ruim. Sem freio, caem no mesmo gradiente roxo, glass card, ponto verde pulsando e hero genérico. A maioria das ferramentas anti-slop combate isso com uma lista de proibições. Este projeto segue o outro caminho: **curadoria mais método**. Ele dá ao agente mais de 120 componentes reais e nomeados, bibliotecas, padrões de navegação e referências — cada um com quando usar, quando evitar e o cuidado de licença ou fundação que importa; o comportamento responsivo vem descrito por entrada quando o componente tem um próprio, e como orientação por categoria quando não tem — mais um fluxo de trabalho para aplicá-los sem colar como vieram.

Escrita para Claude Code, Codex, Cursor, ZCode e qualquer agente que leia o formato `SKILL.md`.

## Instalação

Com o CLI de skills:

```bash
npx skills add Arthur-Bressan/non-slop-components
```

No Claude Code, como plugin:

```
/plugin marketplace add Arthur-Bressan/non-slop-components
/plugin install non-slop-components
```

Manualmente, para qualquer agente:

```bash
git clone https://github.com/Arthur-Bressan/non-slop-components.git
cp -r non-slop-components/skills/non-slop-components ~/.claude/skills/   # Claude Code
cp -r non-slop-components/skills/non-slop-components ~/.agents/skills/    # Codex
```

O que foi verificado até aqui — separado porque são afirmações diferentes:

- **Instalação** — os comandos acima foram rodados no Claude Code e no ZCode. No ZCode só a instalação global funciona (`npx skills add … -a zcode`, em `~/.zcode/skills`): skills colocadas dentro da pasta do projeto (`.claude/`, `.zcode/`, `.agents/`) são ignoradas.
- **Visibilidade** — no ZCode, depois dessa instalação global, a skill aparece na lista de skills da sessão do agente.
- **Uso** — ainda não confirmado. Num teste A/B de sessões limpas (15/12/2026) no ZCode, outra skill de design já instalada disparou nas duas execuções e esta nunca — é exatamente disso que a nota abaixo trata.

Depois, peça ao seu agente para construir ou revisar uma tela. A skill foi escrita para disparar em trabalho de UI — escolher componentes, navegação, landing pages, dashboards, motion — mas numa máquina com outras skills de design instaladas, outra pode disparar primeiro; se ela não disparar, confira a lista de skills do agente.

## O que tem dentro

O catálogo vive em [`skills/non-slop-components/references/`](skills/non-slop-components/references/), dividido pela decisão que você está tomando:

| Arquivo | O que tem |
|---|---|
| [navigation.md](skills/non-slop-components/references/navigation.md) | 17 padrões — navegação de app pela regra do polegar (bottom bar, expanding pill, bottom sheet) e navegação de site com personalidade (morphing menu, layered drawer, diagonal slide…); alguns têm exemplos ao vivo para abrir |
| [component-libraries.md](skills/non-slop-components/references/component-libraries.md) | 23 bibliotecas React/shadcn — shadcn/ui, coss ui, Arc, Magic UI, Cult UI, Kibo UI, ReUI, Intent UI e mais — com notas de fundação e licença |
| [primitives.md](skills/non-slop-components/references/primitives.md) | Base UI, Dice UI, mapcn: a camada de baixo dos componentes |
| [blocks-and-landing.md](skills/non-slop-components/references/blocks-and-landing.md) | Blocos de marketing, referências de hero, padrões de landing e uma seção de Framer com os limites declarados |
| [effects-and-motion.md](skills/non-slop-components/references/effects-and-motion.md) | Vocabulário de motion com nomes, micro-interações, bibliotecas de efeitos, fundos que não são genéricos |
| [inspiration.md](skills/non-slop-components/references/inspiration.md) | Onde olhar antes de pedir: Mobbin, 60fps, Design Spells, referências de tipografia e cor |
| [mockups.md](skills/non-slop-components/references/mockups.md) | Mockups de apresentação, com a checagem de licença que cada um exige |
| [design-md-and-briefs.md](skills/non-slop-components/references/design-md-and-briefs.md) | Fontes de DESIGN.md, skills de gosto, MCPs de design |

As entradas não são todas do mesmo tipo, e o tipo pertence à entrada, não ao arquivo: **código instalável** que você cola ou instala, **referência ao vivo** — sites reais mostrando um padrão; olhe, não cole — e **níveis pagos**, em que a própria entrada diz onde a parte grátis termina. Um arquivo pode misturar tipos — o Component Gallery está em `component-libraries.md` e é um índice de referência, não código. Galeria não é biblioteca, e site de referência não é componente.

E o [`DESIGN.template.md` embarcado](skills/non-slop-components/assets/DESIGN.template.md): um brand harness em branco que você preenche uma vez — tokens, regras de navegação, comportamento responsivo por faixa, orçamento de motion, regras anti-slop e governança do que o agente pode decidir sozinho versus o que precisa de um humano. A skill lê antes de tocar numa tela.

## O método

O catálogo sozinho não salva uma tela. A skill cobra seis hábitos:

1. **Leia o `DESIGN.md` do projeto primeiro.** Tokens e regras vencem os defaults do agente.
2. **Reaproveite do projeto primeiro; abra o catálogo só na lacuna** — navegação de app não é navegação de site; primitivo de dashboard não é bloco de landing.
3. **Defina o comportamento responsivo antes de codar.** O que muda entre ~390 px e desktop, onde fica a ação principal por faixa, o que vira bottom sheet ou drawer — decidido antes, testado em 390×844 e numa janela baixa.
4. **Re-tokenize antes de usar.** Um componente copiado nas suas cores, raios e tipografia é um componente. Colado como veio, é slop com outro nome.
5. **Motion com orçamento:** 120–320 ms, só para confirmar toque, mostrar mudança de estado ou guiar o olho, sempre respeitando `prefers-reduced-motion`. Hover não tem equivalente de toque por padrão — ganha um, ou desliga.
6. **Teste do cinza e do borrão antes de entregar.** Se a hierarquia só funciona porque uma cor está gritando, ou você não sabe onde olhar primeiro com a tela borrada, não está pronto.

## Contribuir

Um componente por pull request, com o link oficial, quando usar, quando evitar e qualquer cuidado de licença ou fundação. Detalhes em [CONTRIBUTING.md](CONTRIBUTING.md). Curadoria é o produto: entrada que é só "mais uma galeria de cards animados" será recusada com agradecimento.

## Licença

MIT. Veja [LICENSE](LICENSE). O catálogo aponta para bibliotecas e sites de terceiros; cada um mantém a própria licença — confira o cuidado da entrada antes de uso comercial.
