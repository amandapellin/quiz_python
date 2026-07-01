# Roteiro de Defesa — Quiz de Padrões de Projeto

Página única para consulta durante a apresentação. Para cada padrão: **onde é
definido**, **onde é usado** (com arquivo e linha) e **o que dizer**.

---

## Por onde começar

Comece pela **Facade** (`facade.py`, classe `Quiz`). Ela é o ponto de encontro
dos padrões: por dentro usa Factory Method, Builder e Strategy. A partir dela
todos os outros padrões aparecem naturalmente.

**Fluxo geral (uma frase):**
`cliente → Quiz (Facade) → QuizBuilder (Builder) → Repository (+Factory Method) + Strategy → QuizSession → apresentação (Template Method)`

---

## Os 5 padrões

### 1. Factory Method — Criacional — `factory_method.py`
- **Definido:** `QuestionFactory` (abstrato) + `JsonQuestionFactory` (concreto).
- **Usado:** `facade.py:31` injeta `JsonQuestionFactory()` no repositório; o
  repositório o chama em `repository.py:8` (`factory.load(source)`).
- **Dizer:** "Converter os dicionários crus do JSON em objetos `Question` é
  responsabilidade da fábrica. Trocar a fonte (CSV, API) é só criar uma nova
  subclasse — o resto do sistema não muda. A fábrica também é o único ponto
  onde as strings viram enums `Category`/`Difficulty`."

### 2. Strategy — Comportamental — `strategy.py`
- **Definido:** `SelectionStrategy` (abstrato) + `RandomSelection`,
  `SequentialSelection`, `DifficultyProgressionSelection`.
- **Usado:** `builder.py:59` (`self._strategy.select(questions)`); a estratégia
  é escolhida na UI (`template_method_screens.py:111`) e no terminal.
- **Dizer:** "A ordem das questões varia (aleatória, sequencial, progressiva).
  Cada ordem é uma classe intercambiável com a mesma interface `select`, o que
  evita uma cadeia de `if/else` de ordenação."

### 3. Builder — Criacional — `builder.py`
- **Definido:** `QuizBuilder` (constrói) + `QuizSession` (produto).
- **Usado:** `facade.py:47-55` — `Quiz.iniciar` encadeia
  `.with_difficulty().with_category().with_strategy().with_limit().build()`.
- **Dizer:** "Montar uma sessão envolve vários parâmetros opcionais escolhidos
  em momentos diferentes. A interface fluente evita um construtor gigante; o
  `build()` orquestra filtro (repositório) + ordem (Strategy) + corte (limite)
  e devolve uma `QuizSession` pronta."

### 4. Facade — Estrutural — `facade.py`
- **Definido:** `Quiz` — expõe apenas `contar` e `iniciar`.
- **Usado:** `app.py`, `template_method_screens.py`, `template_method_runner.py`
  e `main.py` — todos os clientes só falam com `Quiz`.
- **Dizer:** "Sem a fachada, cada cliente (Streamlit e terminal) teria que
  repetir a montagem entre fábrica, repositório, builder e estratégias. O `Quiz`
  encapsula essa coordenação — é onde os outros padrões se encontram."

### 5. Template Method — Comportamental — 2 aplicações
- **`template_method_runner.py`** (terminal): `QuizRunner.run()` (`:33`) fixa o
  fluxo da partida; `TerminalQuizRunner` implementa os passos de I/O.
- **`template_method_screens.py`** (Streamlit): `Screen.render()` (`:66`) fixa
  `header → body → controls`; `ConfigScreen`/`QuestionScreen`/`ResultScreen`
  implementam os passos.
- **Dizer:** "O esqueleto é fixo, os passos variam. Uso o mesmo padrão duas
  vezes: no terminal (fluxo sequencial e bloqueante) e no frontend (estrutura de
  tela, que combina com o modelo de re-execução do Streamlit)."

---

## Tabela-resumo

| Decisão da sessão | Responsável | Padrão | Arquivo |
|-------------------|-------------|--------|---------|
| *Como criar* cada questão | `JsonQuestionFactory` | Factory Method | `factory_method.py` |
| *O quê* (filtro) | `QuestionRepository.filter` | (consulta) | `repository.py` |
| *Em que ordem* | `SelectionStrategy` | Strategy | `strategy.py` |
| *Quantas* e *montar* | `QuizBuilder` | Builder | `builder.py` |
| *Esconder a montagem* | `Quiz` | Facade | `facade.py` |
| *Conduzir partida / telas* | `QuizRunner` / `Screen` | Template Method | `template_method_runner.py` / `template_method_screens.py` |

As três categorias do GoF estão cobertas: **Criacional** (Factory Method,
Builder), **Estrutural** (Facade) e **Comportamental** (Strategy, Template
Method).

---

## Perguntas prováveis do professor

- **"Cadê o Builder sendo usado?"** → `facade.py:47-55` (a cadeia fluente dentro
  de `iniciar`).
- **"E o Factory Method, quem chama?"** → `facade.py:31` cria a fábrica;
  `repository.py:8` a executa com `factory.load`.
- **"Por que Factory Method e não Abstract Factory?"** → Não há *famílias* de
  produtos relacionados por fonte, só um produto (`Question`); Abstract Factory
  seria complexidade sem retorno.
- **"Por que a Facade tem métodos em português?"** → Escolha intencional: a
  interface pública (fronteira com o cliente) fica em PT (`contar`/`iniciar`);
  os nomes internos seguem a nomenclatura canônica do GoF (`build`, `load`,
  `select`). Está comentado no topo de `facade.py`.
</content>
