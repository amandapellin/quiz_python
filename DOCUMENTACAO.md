# Documentação Completa — Quiz de Padrões de Projeto

Este documento reúne, em um só lugar, **a explicação de todo o código** (arquivo por
arquivo, classe por classe, método por método) e **a justificativa de escolha de cada
padrão de projeto**. Serve como material de estudo e de defesa do trabalho.

---

## Sumário

1. [Visão geral da arquitetura](#1-visão-geral-da-arquitetura)
2. [Padrões implementados e justificativas](#2-padrões-implementados-e-justificativas)
3. [Detalhamento do código](#3-detalhamento-do-código)
4. [Como executar](#4-como-executar)

---

## 1. Visão geral da arquitetura

O projeto separa o **núcleo (domínio)** da **apresentação (interface)**. O mesmo núcleo é
consumido por dois modos de jogo — **terminal** e **interface gráfica (Streamlit)** — que
compartilham toda a lógica de negócio e diferem apenas na entrada/saída.

```
data/quiz.json               → fonte de dados (as questões)
models.py                    → tipos de domínio (Question, Option) + enums (Category, Difficulty)
factory_method.py            → Factory Method: cria Question a partir dos dados
repository.py                → carrega e filtra as questões
strategy.py                  → Strategy: define a ORDEM das questões
builder.py                   → Builder: monta a sessão (filtro + ordem + quantidade)
facade.py                    → Facade: porta única do subsistema
template_method_runner.py    → Template Method: modo de jogo em terminal
template_method_screens.py   → Template Method: telas do frontend Streamlit
app.py                       → entrada da interface Streamlit
main.py                      → lançador: menu que escolhe o modo (terminal ou gráfico)
```

**Fluxo comum aos dois modos:**

```
cliente (app.py ou main.py)
  → Quiz (Facade)
      → QuestionRepository (+ Factory Method)
      → QuizBuilder (+ Strategy, + limite)
      → QuizSession (produto pronto)
  → apresentação:
      • terminal  → QuizRunner.run()     (Template Method)
      • Streamlit → Screen.render()       (Template Method)
```

### Padrões e categorias do GoF

| Padrão | Categoria | Arquivo |
|--------|-----------|---------|
| **Factory Method** | Criacional | `factory_method.py` |
| **Builder** | Criacional | `builder.py` |
| **Strategy** | Comportamental | `strategy.py` |
| **Template Method** | Comportamental | `template_method_runner.py`, `template_method_screens.py` |
| **Facade** | Estrutural | `facade.py` |

As três categorias do GoF (criacional, estrutural e comportamental) estão cobertas.

---

## 2. Padrões implementados e justificativas

Cada padrão foi escolhido para resolver um **problema concreto do projeto**, não como
enfeite.

### 2.1 Factory Method (criacional) — `factory_method.py`

**Problema:** converter os dicionários crus do `quiz.json` em objetos `Question`/`Option`
é uma lógica que não deve ficar espalhada por quem *usa* as questões — e a fonte de dados
pode mudar.

**Justificativa:**
- A interface abstrata (`QuestionFactory.load(source) -> list[Question]`) é **agnóstica de
  formato**: não menciona `dict` nem qualquer detalhe do JSON. Cada subclasse encapsula a
  leitura da sua própria fonte.
- Uma fonte futura (CSV, API) vira apenas uma nova subclasse, sem tocar no repositório nem
  no restante do sistema (princípio aberto/fechado). O formato cru fica como detalhe
  **privado** de cada fábrica (na `JsonQuestionFactory`, um `TypedDict` interno).
- A fábrica é o **ponto único de conversão** de strings/números em enums (`Category`,
  `Difficulty`): um valor inválido no JSON falha já na criação, não durante o jogo.

**Por que não Abstract Factory:** só se justificaria com *famílias* de produtos
relacionados (ex.: questão + validador + formatador por fonte), que não existem aqui.

### 2.2 Strategy (comportamental) — `strategy.py`

**Problema:** a **ordem** das questões varia — aleatória, sequencial ou progressiva por
dificuldade.

**Justificativa:**
- Evita uma cadeia de `if/else` de ordenação na UI ou no repositório.
- Cada modo é uma classe isolada e intercambiável que implementa a mesma interface
  (`select`), permitindo trocar o algoritmo em tempo de execução.
- Centralizou a ordenação, eliminando duplicação que antes existia entre o repositório e a
  interface.

### 2.3 Builder (criacional) — `builder.py`

**Problema:** montar uma sessão envolve **vários parâmetros opcionais** (dificuldade,
categoria, ordem, quantidade) escolhidos em momentos diferentes.

**Justificativa:**
- Evita um construtor com muitos argumentos. A interface fluente
  (`with_difficulty().with_category().with_strategy().with_limit()`) configura a sessão de
  forma progressiva.
- O `build()` orquestra filtro (repositório) + ordem (Strategy) + corte (limite) e devolve
  uma `QuizSession` pronta e consistente.

### 2.4 Facade (estrutural) — `facade.py`

**Problema:** sem uma fachada, cada cliente (Streamlit e terminal) precisaria conhecer e
repetir a sequência de montagem entre fábrica, repositório, builder e estratégias —
gerando acoplamento e duplicação.

**Justificativa:**
- A classe `Quiz` encapsula essa coordenação e expõe apenas `contar` e `iniciar`.
- Os clientes dependem só da fachada, não das classes internas; o `app.py` ficou enxuto.
- É o ponto onde os outros padrões se encontram (usa Factory, Builder e Strategy por
  dentro), o que reduz acoplamento e evita duplicar a montagem entre os dois modos.

### 2.5 Template Method (comportamental) — `template_method_runner.py` e `template_method_screens.py`

**Problema:** o fluxo de uma partida é o mesmo, mas a entrada/saída muda conforme o modo; e
o frontend tem telas com estrutura comum, porém conteúdo diferente.

**Justificativa (duas aplicações, cada uma adequada ao seu modelo de execução):**
- **Modo de jogo (`template_method_runner.py`)**: `QuizRunner.run()` fixa o fluxo da partida (configurar →
  apresentar → ler → feedback → resultado); `TerminalQuizRunner` implementa os passos de
  I/O. Esqueleto sequencial e bloqueante — adequado ao terminal.
- **Estrutura do frontend (`template_method_screens.py`)**: `Screen.render()` fixa a estrutura de uma tela
  (`header → body → controls`); cada fase (`ConfigScreen`, `QuestionScreen`, `ResultScreen`)
  implementa os passos. Como renderizar uma tela não é bloqueante, encaixa no modelo de
  re-execução do Streamlit, ao contrário de um laço único.

> **Nota de granularidade:** a decomposição para em `header/body/controls` porque é aí que
> existe estrutura *compartilhada e variável* entre as telas. Quebrar o conteúdo único de
> cada tela em sub-templates criaria esqueletos com um único implementador — abstração sem
> retorno. Conteúdo específico que cresça deve ser organizado em métodos privados, não em
> novos templates.

### 2.6 Por que esse conjunto funciona junto

| Decisão da sessão | Responsável | Padrão |
|-------------------|-------------|--------|
| *Como criar* cada questão | `JsonQuestionFactory` | Factory Method |
| *O quê* (filtro) | `QuestionRepository.filter` | (consulta) |
| *Em que ordem* | `SelectionStrategy` | Strategy |
| *Quantas* e *montar* | `QuizBuilder` | Builder |
| *Esconder a montagem* | `Quiz` | Facade |
| *Conduzir a partida / estruturar telas* | `QuizRunner` / `Screen` | Template Method |

Os padrões colaboram (a fábrica abastece o repositório; a fachada usa builder + strategy; os
runners/telas consomem a fachada), em vez de existirem isolados.

---

## 3. Detalhamento do código

### `models.py` — Tipos de domínio

Estruturas de dados puras e enumerações.

- **`class Category(Enum)`** — categorias dos padrões. Valores em inglês (`"creational"`,
  `"structural"`, `"behavioral"`) que batem com o JSON.
  - **`label` (property)** — rótulo em português para a UI (ex.: `"Criacionais"`).
- **`class Difficulty(IntEnum)`** — níveis `EASY=1`, `MEDIUM=2`, `HARD=3`. É `IntEnum` para
  comparar e ordenar como inteiro.
  - **`label` (property)** — rótulo em português (ex.: `"Fácil"`).
- **`@dataclass class Option`** — uma alternativa: `text: str`, `is_correct: bool`.
- **`@dataclass class Question`** — uma questão: `id`, `category: Category`, `pattern_name`,
  `difficulty: Difficulty`, `question`, `options: list[Option]`, `explanation`, `hint`,
  `source`. Categoria e dificuldade são enums (a conversão é feita pela fábrica).

### `factory_method.py` — Factory Method

- **`class QuestionFactory(ABC)`** — criador abstrato.
  - **`load(source: str) -> list[Question]`** *(abstrato)* — contrato agnóstico de formato:
    recebe a referência da fonte e devolve as questões. Não expõe `dict` nem o formato.
- **`_OptionData` / `_QuestionData` (TypedDict)** — descrevem o formato cru do `quiz.json`.
  São **privados** (detalhe interno da fábrica JSON), usados só para tipagem estática.
- **`class JsonQuestionFactory(QuestionFactory)`** — criador concreto.
  - **`load(source)`** — abre o arquivo, lê o JSON e constrói cada questão.
  - **`_build_question(raw: _QuestionData) -> Question`** *(privado)* — monta a `Question`
    com argumentos nomeados, **convertendo** `category`/`difficulty` em `Category`/`Difficulty`
    (valor inválido falha aqui).
  - **`_build_option(raw: _OptionData) -> Option`** *(privado)* — monta uma `Option`.

### `repository.py` — Repositório

- **`class QuestionRepository`**
  - **`__init__(source, factory: QuestionFactory)`** — recebe a fonte e a fábrica (tipo
    abstrato, por injeção de dependência) e delega o carregamento a `factory.load(source)`.
    O repositório **não conhece o formato** dos dados.
  - **`filter(difficulty: Difficulty | None, category: Category | None) -> list[Question]`**
    — devolve as questões que batem com os filtros (compara enum com enum). Usa
    `is not None` para não confundir um valor `0` com "sem filtro".

### `strategy.py` — Strategy

- **`class SelectionStrategy(ABC)`** — interface com **`select(questions) -> list`**
  *(abstrato)*.
- **`class RandomSelection`** — embaralha uma cópia (não muta a entrada).
- **`class SequentialSelection`** — ordena por `id`.
- **`class DifficultyProgressionSelection`** — ordena por `(difficulty, id)`.

### `builder.py` — Builder

- **`@dataclass class QuizSession`** — produto do Builder.
  - **`questions: list[Question]`** — questões já filtradas, ordenadas e limitadas.
  - **`total` (property)** — quantidade de questões.
- **`class QuizBuilder`**
  - **`__init__(repository)`** — guarda o repositório e inicializa os padrões (sem filtro,
    `RandomSelection`, sem limite).
  - **`with_difficulty(d)` / `with_category(c)` / `with_strategy(s)` / `with_limit(n)`** —
    setters fluentes; cada um retorna `self`.
  - **`build() -> QuizSession`** — filtra no repositório, aplica a estratégia, corta pelo
    limite e devolve a `QuizSession`.

### `facade.py` — Facade

- **`class Quiz`**
  - **`__init__(path=DATA_PATH)`** — cria o `QuestionRepository` com a `JsonQuestionFactory`
    (esconde a fábrica do cliente).
  - **`contar(difficulty, category) -> int`** — quantidade de questões disponíveis para os
    filtros (usado no preview).
  - **`iniciar(difficulty, category, strategy, limit) -> QuizSession`** — monta a sessão
    encadeando o `QuizBuilder` internamente.

### `template_method_runner.py` — Template Method (modo terminal)

- **`class QuizRunner(ABC)`** — define o esqueleto da partida.
  - **`__init__(quiz: Quiz)`** — guarda a fachada.
  - **`run()`** — **template method**: chama `show_intro` → `choose_config` →
    `quiz.iniciar` → laço de questões (`present_question` → `read_answer` → contabiliza →
    `show_feedback`) → `show_result`. Trata sessão vazia via `show_empty`.
  - **`show_intro()` / `show_empty()`** — ganchos com comportamento padrão (vazio).
  - **`choose_config()`, `present_question()`, `read_answer()`, `show_feedback()`,
    `show_result()`** *(abstratos)* — passos de I/O que variam por modo.
- **`class TerminalQuizRunner(QuizRunner)`** — implementação para terminal.
  - **`show_intro()` / `show_empty()`** — cabeçalho e mensagem de "sem questões".
  - **`choose_config()`** — exibe os menus (dificuldade, categoria, ordem, quantidade) e
    devolve a tupla de configuração.
  - **`present_question()`** — imprime a questão, embaralha e guarda as alternativas em
    `_current_options`, lista com rótulos A–D e a opção de dica.
  - **`read_answer()`** — lê a resposta (aceita `H` para dica) e devolve a `Option`
    escolhida.
  - **`show_feedback()`** — imprime acerto/erro e, no erro, a resposta certa, explicação e
    fonte.
  - **`show_result()`** — imprime o placar e a mensagem de desempenho.
  - **`_choose_from(title, options)` / `_choose_limit(difficulty, category)`** *(privados)* —
    auxiliares de menu e de quantidade (este usa `quiz.contar`).

### `template_method_screens.py` — Template Method (frontend Streamlit)

- **Mapas de rótulo → enum/estratégia:** `DIFFICULTY_OPTIONS`, `CATEGORY_OPTIONS`,
  `STRATEGY_OPTIONS` (evitam valores mágicos na UI).
- **Funções de estado** *(privadas)*:
  - **`_start(session)`** — inicia a sessão e zera os contadores em `st.session_state`.
  - **`_reset()`** — volta à fase de configuração.
  - **`_shuffled_options(index)`** — embaralha as alternativas **uma vez** por questão e
    memoriza em `session_state` (estabilidade entre re-execuções).
- **`class Screen(ABC)`** — estrutura comum de uma tela.
  - **`__init__(quiz)`** — guarda a fachada.
  - **`render()`** — **template method**: `header()` → `body()` → `controls()`.
  - **`header()`** — gancho com comportamento padrão (vazio).
  - **`body()`, `controls()`** *(abstratos)*.
- **`class ConfigScreen(Screen)`** — tela de configuração.
  - **`header()`** — título e legenda.
  - **`body()`** — selectboxes de filtro, preview de quantidade (`quiz.contar`) e slider de
    limite.
  - **`controls()`** — botão "Iniciar quiz": monta a sessão via `quiz.iniciar` e troca de
    fase.
- **`class QuestionScreen(Screen)`** — tela de uma questão.
  - **`header()`** — barra de progresso e categoria/dificuldade.
  - **`body()`** — enunciado, alternativas (`radio`), dica e, se já respondida, o feedback
    (acerto/erro, explicação, fonte).
  - **`controls()`** — botão "Responder" (avalia e pontua) ou "Próxima/Ver resultado".
- **`class ResultScreen(Screen)`** — tela de resultado.
  - **`header()`** — título "Resultado".
  - **`body()`** — métrica de acertos e mensagem de desempenho.
  - **`controls()`** — botão "Jogar novamente".

### `app.py` — Interface Streamlit (entrada)

- **`get_quiz() -> Quiz`** — cria a fachada; decorada com `@st.cache_resource` (instância
  única no servidor, evita reler o JSON a cada re-execução).
- **`main()`** — define a configuração da página, lê a fase em `st.session_state` e delega à
  `Screen` correspondente, passando a fachada.

### `main.py` — Lançador (menu de modos)

Ponto de entrada único do programa. Pergunta ao usuário qual modo de jogo deseja e direciona:
- **Terminal** — executa `TerminalQuizRunner(Quiz()).run()` no próprio processo.
- **Interface gráfica** — inicia o servidor Streamlit como subprocesso
  (`subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])`), que abre o
  navegador. O `sys.executable` garante o uso do Python do ambiente virtual.

Os dois modos compartilham o mesmo domínio (fábrica, repositório, builder, estratégias e a
Facade); muda apenas a apresentação. (`app.py` continua podendo ser executado diretamente.)

### `data/quiz.json` — Dados

Estrutura `quiz.questions`, onde cada questão tem `id`, `category`, `pattern_name`,
`difficulty`, `question`, `options` (cada uma com `text` e `is_correct`), `explanation`,
`hint` e `source`. É o formato lido pela `JsonQuestionFactory`.

---

## 4. Como executar

```bash
# Programa com menu de modos (terminal ou interface gráfica)
.venv/bin/python main.py

# Direto na interface gráfica (Streamlit), se preferir
.venv/bin/streamlit run app.py
```
