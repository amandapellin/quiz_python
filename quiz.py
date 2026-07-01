from factories import JsonQuestionFactory
from models import Category, Difficulty
from question_repository import QuestionRepository
from quiz_builder import QuizBuilder, QuizSession
from selection_strategies import SelectionStrategy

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
        builder = (
            QuizBuilder(self._repository)
            .with_difficulty(difficulty)
            .with_category(category)
            .with_limit(limit)
        )
        if strategy is not None:
            builder.with_strategy(strategy)
        return builder.build()
