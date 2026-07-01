from dataclasses import dataclass

from models import Category, Difficulty, Question
from question_repository import QuestionRepository
from selection_strategies import RandomSelection, SelectionStrategy


@dataclass
class QuizSession:
    # Produto do Builder: as questões já filtradas e ordenadas para a sessão.

    questions: list[Question]

    @property
    def total(self) -> int:
        return len(self.questions)


class QuizBuilder:
    # Monta uma `QuizSession` passo a passo a partir das escolhas do usuário.
    # Combina o filtro do repositório (dificuldade/categoria) com a estratégia de seleção, expondo uma interface fluente.


    def __init__(self, repository: QuestionRepository):
        self._repository = repository
        self._difficulty: Difficulty | None = None
        self._category: Category | None = None
        self._strategy: SelectionStrategy = RandomSelection()
        self._limit: int | None = None

    def with_difficulty(self, difficulty: Difficulty | None) -> "QuizBuilder":
        self._difficulty = difficulty
        return self

    def with_category(self, category: Category | None) -> "QuizBuilder":
        self._category = category
        return self

    def with_strategy(self, strategy: SelectionStrategy) -> "QuizBuilder":
        self._strategy = strategy
        return self

    def with_limit(self, limit: int | None) -> "QuizBuilder":
        # Limita a sessão às primeiras `limit` questões (None = todas).
        self._limit = limit
        return self

    def build(self) -> QuizSession:
        questions = self._repository.filter(self._difficulty, self._category)
        questions = self._strategy.select(questions)
        if self._limit is not None:
            questions = questions[: self._limit]
        return QuizSession(questions=questions)
