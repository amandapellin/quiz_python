from factories import QuestionFactory
from models import Category, Difficulty, Question


class QuestionRepository:
    def __init__(self, source: str, factory: QuestionFactory):
        # A fábrica encapsula o formato da fonte; o repositório só guarda e consulta.
        self._questions = factory.load(source)

    def get_all(self) -> list[Question]:
        return list(self._questions)

    def filter(self, difficulty: Difficulty | None = None, category: Category | None = None) -> list[Question]:
        result = list(self._questions)
        if difficulty is not None:
            result = [q for q in result if q.difficulty == difficulty]
        if category is not None:
            result = [q for q in result if q.category == category]
        return result
