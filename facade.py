# ══════════════════════════════════════════════════════════════════════════
# PADRÃO: Facade (Estrutural)
#   DEFINIDO aqui:  Quiz — porta única do subsistema (só expõe contar/iniciar)
#   USADO em:       app.py, template_method_screens.py,
#                   template_method_runner.py, main.py (todos os clientes)
#
#   É o ponto de encontro dos padrões: por dentro usa Factory Method
#   (via repository), Builder e Strategy.
#
#   Convenção de nomes (intencional): a interface PÚBLICA da fachada está em
#   português (contar/iniciar) por ser a fronteira com o cliente; os nomes
#   internos seguem a nomenclatura canônica do GoF (build, load, select...).
# ══════════════════════════════════════════════════════════════════════════
from builder import QuizBuilder, QuizSession
from factory_method import JsonQuestionFactory
from models import Category, Difficulty
from repository import QuestionRepository
from strategy import SelectionStrategy

DATA_PATH = "data/quiz.json"


class Quiz:
    """Facade: porta única para o subsistema do quiz.

    Esconde do cliente (terminal ou Streamlit) a coordenação entre fábrica,
    repositório, builder e estratégias de seleção.
    """

    def __init__(self, path: str = DATA_PATH):
        self._repository = QuestionRepository(path, JsonQuestionFactory())

    def contar(
        self,
        difficulty: Difficulty | None = None,
        category: Category | None = None,
    ) -> int:
        """Quantas questões existem com os filtros dados (para o preview)."""
        return len(self._repository.filter(difficulty, category))

    def iniciar(
        self,
        difficulty: Difficulty | None = None,
        category: Category | None = None,
        strategy: SelectionStrategy | None = None,
        limit: int | None = None,
    ) -> QuizSession:
        """Monta a sessão de quiz pronta para ser jogada."""
        return (
            QuizBuilder(self._repository)
            .with_difficulty(difficulty)
            .with_category(category)
            .with_strategy(strategy)  # None mantém a estratégia padrão
            .with_limit(limit)
            .build()
        )
