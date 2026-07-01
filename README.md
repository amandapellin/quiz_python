# Proposta de estrutura para quiz

quiz/
├── data/
│   └── quiz.json
├── models.py                     (domínio: Question, Option, enums)
├── factory_method.py             (Factory Method)
├── repository.py                 (Repositório: carrega e filtra)
├── strategy.py                   (Strategy)
├── builder.py                    (Builder)
├── facade.py                     (Facade)
├── template_method_runner.py     (Template Method — modo terminal)
├── template_method_screens.py    (Template Method — telas do frontend)
├── app.py                        (interface Streamlit)
└── main.py                       (lançador: menu de modos terminal/gráfico)

# Documentação do Projeto: Quiz de Padrões de Projeto

Este documento detalha a arquitetura do projeto, descrevendo a função de cada arquivo, classe e método. A aplicação está estruturada com base na separação entre as regras de negócio (domínio) e a interface do usuário (apresentação), utilizando padrões de projeto estruturados.

## Visão Geral da Arquitetura

O código-fonte está dividido da seguinte forma:

* **`data/quiz.json`**: Fonte de dados contendo as questões.
* **`models.py`**: Definição dos tipos de domínio (`Question`, `Option`) e enumerações.
* **`factory_method.py`**: Implementação do padrão Factory Method para instanciar as questões.
* **`repository.py`**: Repositório responsável por carregar e filtrar os dados.
* **`strategy.py`**: Implementação do padrão Strategy para determinar a ordem das questões.
* **`builder.py`**: Implementação do padrão Builder para estruturar a sessão do quiz.
* **`facade.py`**: Implementação do padrão Facade, oferecendo uma porta única para o subsistema do quiz.
* **`template_method_runner.py`**: Implementação do padrão Template Method para o modo de jogo em terminal.
* **`template_method_screens.py`**: Implementação do padrão Template Method para estruturar as telas do frontend Streamlit.
* **`app.py`**: Interface gráfica desenvolvida com a biblioteca Streamlit (consome a Facade e despacha as telas).
* **`main.py`**: Lançador do programa; exibe um menu e direciona para o modo terminal ou para a interface gráfica.

### Padrões de Projeto Implementados

| Padrão | Categoria | Arquivo |
| --- | --- | --- |
| **Factory Method** | Criacional | `factory_method.py` |
| **Builder** | Criacional | `builder.py` |
| **Strategy** | Comportamental | `strategy.py` |
| **Template Method** | Comportamental | `template_method_runner.py`, `template_method_screens.py` |
| **Facade** | Estrutural | `facade.py` |

---

## Estrutura e Padrões de Projeto

Abaixo está a descrição técnica do propósito de cada padrão dentro do escopo do projeto.

### Factory Method (Criacional) — `factory_method.py`

Este padrão centraliza a conversão de dados brutos (dicionários do JSON) em objetos de domínio (`Question` e `Option`).

A interface abstrata `QuestionFactory` define o método `load(source)`, que é agnóstico de formato: não expõe `dict` nem detalhes do JSON. Cada subclasse encapsula a leitura da sua própria fonte, de modo que uma nova origem (CSV, API) é apenas uma nova subclasse, sem alterar o repositório. A implementação concreta (`JsonQuestionFactory`) também atua como o único ponto de conversão de strings simples para as enumerações do sistema (`Category` e `Difficulty`), garantindo que dados inválidos na origem resultem em erro durante a instanciação, e não durante a execução do quiz.

### Strategy (Comportamental) — `strategy.py`

O Strategy é utilizado para isolar os diferentes algoritmos de ordenação das questões do quiz.

Em vez de utilizar múltiplas estruturas condicionais (`if/else`) na interface ou no repositório para definir a ordem (aleatória, sequencial ou por dificuldade), cada método de ordenação é encapsulado em uma classe própria (`RandomSelection`, `SequentialSelection`, `DifficultyProgressionSelection`). Todas implementam a mesma interface base, permitindo a troca do algoritmo de ordenação em tempo de execução sem modificar o código consumidor.

### Builder (Criacional) — `builder.py`

O Builder gerencia a configuração de uma sessão de quiz, que requer a definição de múltiplos parâmetros opcionais (dificuldade, categoria, ordem de seleção e limite de questões).

A classe `QuizBuilder` evita a criação de um construtor complexo com muitos argumentos. O padrão permite o encadeamento de métodos para configurar a sessão de forma progressiva e, ao final, o método `build()` orquestra a filtragem no repositório, a ordenação pela Strategy e o corte numérico, retornando o objeto final `QuizSession`.

### Facade (Estrutural) — `facade.py`

O Facade oferece uma interface única e simplificada para o subsistema de montagem do quiz, que envolve a coordenação entre a fábrica, o repositório, o builder e as estratégias de seleção.

Sem o padrão, cada cliente (a interface Streamlit e o modo terminal) precisaria conhecer e repetir a sequência de montagem dessas peças, gerando acoplamento e duplicação. A classe `Quiz` encapsula essa coordenação e expõe apenas dois métodos de alto nível (`contar` e `iniciar`), de modo que os clientes dependem somente da fachada e não das classes internas do subsistema.

### Template Method (Comportamental) — `template_method_runner.py` e `template_method_screens.py`

O Template Method define o esqueleto fixo de um procedimento em uma classe base, delegando os passos variáveis às subclasses. No projeto, ele é aplicado em duas frentes distintas, cada uma adequada ao seu modelo de execução:

* **Modo de jogo (`template_method_runner.py`)**: a classe `QuizRunner` define o método `run()`, que fixa o fluxo de uma partida (configurar, apresentar cada questão, ler a resposta, dar feedback e exibir o resultado). Os passos de entrada e saída são abstratos; a subclasse `TerminalQuizRunner` os implementa para o terminal. Esse esqueleto sequencial e bloqueante é adequado ao terminal.
* **Estrutura do frontend (`template_method_screens.py`)**: a classe `Screen` define o método `render()`, que fixa a estrutura de uma tela (cabeçalho, corpo e controles). Cada fase do aplicativo (`ConfigScreen`, `QuestionScreen`, `ResultScreen`) implementa esses passos. Como renderizar uma tela não é uma operação bloqueante, essa aplicação se ajusta ao modelo de re-execução do Streamlit, ao contrário de um laço único.

---

## Descrição dos Arquivos e Classes

### `models.py` (Tipos de Domínio)

Contém as estruturas de dados fundamentais sem lógica de negócio associada.

* **`Category (Enum)`**: Define as três categorias de padrões de projeto (`CREATIONAL`, `STRUCTURAL`, `BEHAVIORAL`). Possui a propriedade `label` que retorna a string traduzida para a interface de usuário.
* **`Difficulty (IntEnum)`**: Define os níveis de dificuldade (`EASY = 1`, `MEDIUM = 2`, `HARD = 3`). Sendo um `IntEnum`, permite comparações numéricas. Também possui a propriedade `label`.
* **`Option (dataclass)`**: Armazena o texto de uma alternativa (`text`) e um booleano indicando se é a resposta correta (`is_correct`).
* **`Question (dataclass)`**: Representa a questão completa, contendo atributos como identificador (`id`), categoria e dificuldade (como enums), nome do padrão, enunciado da questão, lista de instâncias de `Option`, explicação, dica e fonte.

### `factory_method.py` (Fábricas)

* **`QuestionFactory (ABC)`**: Classe abstrata que define a assinatura do método `load(source)`, agnóstico de formato, que retorna a lista de questões.
* **`_OptionData` / `_QuestionData` (TypedDict)**: Tipos privados que descrevem o formato cru do `quiz.json`, usados apenas para tipagem estática dentro da fábrica JSON.
* **`JsonQuestionFactory`**: Subclasse concreta que implementa `load`, abrindo o arquivo e interpretando o JSON. Os métodos privados `_build_question` e `_build_option` montam os objetos `Question`/`Option` com argumentos nomeados, convertendo as strings de categoria e dificuldade em suas respectivas enumerações.

### `repository.py` (Repositório)

Responsável pelo acesso aos dados persistidos.

* **`QuestionRepository`**:
* `__init__`: Recebe a fonte e a injeção da fábrica abstrata, delegando o carregamento a `factory.load(source)`. Não conhece o formato dos dados.
* `filter`: Itera sobre a lista de questões e retorna apenas aquelas que correspondem às instâncias exatas das enums `Difficulty` e `Category` passadas como argumento.



### `strategy.py` (Estratégias de Seleção)

* **`SelectionStrategy (ABC)`**: Interface base que exige a implementação do método `select`, o qual recebe e retorna uma lista de objetos `Question`.
* **`RandomSelection`**: Faz uma cópia da lista recebida e utiliza `random.shuffle` para embaralhar os itens.
* **`SequentialSelection`**: Retorna a lista ordenada crescentemente pelo atributo `id`.
* **`DifficultyProgressionSelection`**: Ordena a lista com base no atributo `difficulty` e utiliza o `id` como critério de desempate.

### `builder.py` (Construtor de Sessão)

* **`QuizSession (dataclass)`**: Armazena a lista final de questões prontas para o consumo pela interface e provê uma propriedade `total` com o tamanho da lista.
* **`QuizBuilder`**:
* Possui métodos de configuração (`with_difficulty`, `with_category`, `with_strategy`, `with_limit`) que alteram o estado interno do construtor e retornam a própria instância (`self`).
* `build`: Executa as regras encadeadas aplicando o filtro no repositório, chamando o método `select` da estratégia configurada, fatiando a lista com base no limite estabelecido e retornando a `QuizSession` resultante.



### `facade.py` (Facade)

* **`Quiz`**: Fachada que possui o `QuestionRepository` (já montado com a `JsonQuestionFactory`) e esconde a coordenação do subsistema.
* `contar`: Retorna a quantidade de questões disponíveis para os filtros informados (usado no preview da interface).
* `iniciar`: Monta e retorna uma `QuizSession`, encadeando internamente o `QuizBuilder` com a dificuldade, categoria, estratégia e limite recebidos.

### `template_method_runner.py` (Template Method — Modo Terminal)

* **`QuizRunner (ABC)`**: Classe base que define o método `run()` (o template method) com o fluxo fixo de uma partida. Declara os passos abstratos (`choose_config`, `present_question`, `read_answer`, `show_feedback`, `show_result`) e ganchos opcionais (`show_intro`, `show_empty`).
* **`TerminalQuizRunner`**: Subclasse que implementa cada passo para o terminal, utilizando `print` e `input`. Apresenta os menus de configuração, embaralha e exibe as alternativas, lê a resposta (com suporte a dica) e imprime feedback e resultado.

### `template_method_screens.py` (Template Method — Telas do Frontend)

* **`Screen (ABC)`**: Classe base que define o método `render()` (o template method) com a estrutura `header → body → controls`. `header` é um gancho com comportamento padrão; `body` e `controls` são abstratos.
* **`ConfigScreen`**: Tela de configuração (menus de filtro, preview de quantidade e seletor de limite; o botão inicia a sessão via Facade).
* **`QuestionScreen`**: Tela de uma questão (barra de progresso, enunciado, alternativas, dica, verificação da resposta e avanço).
* **`ResultScreen`**: Tela de resultado (percentual de acertos e mensagem de desempenho).
* Funções auxiliares de estado (`_start`, `_reset`, `_shuffled_options`) controlam a fase e a estabilidade das alternativas no `st.session_state`.

### `app.py` (Interface Streamlit)

Script principal da interface gráfica. Ficou enxuto: não contém lógica de filtro/ordenação nem montagem do subsistema.

* **`get_quiz`**: Instancia e retorna a Facade `Quiz`. Utiliza o decorador `@st.cache_resource` para manter a instância na memória do servidor e evitar leituras repetidas do disco.
* **`main`**: Lê a fase atual em `st.session_state` e delega a renderização à `Screen` correspondente (`ConfigScreen`, `QuestionScreen` ou `ResultScreen`), passando a fachada.

### `main.py` (Lançador)

Ponto de entrada único do programa. Exibe um menu com os modos de jogo e direciona: para o terminal, executa `TerminalQuizRunner(Quiz()).run()` no próprio processo; para a interface gráfica, inicia o servidor Streamlit como subprocesso (`subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])`). Os dois modos compartilham exatamente o mesmo domínio (fábrica, repositório, builder e estratégias), apenas com uma apresentação diferente.

### `data/quiz.json` (Dados)

O arquivo de banco de dados estático que contém o array com as propriedades de cada questão mapeadas na estrutura lida pela `JsonQuestionFactory`.