# ══════════════════════════════════════════════════════════════════════════
# PADRÃO: Factory Method (Criacional)
#   DEFINIDO aqui:  QuestionFactory (criador abstrato)
#                   JsonQuestionFactory (criador concreto: lê o quiz.json)
#   USADO em:       facade.py     → Quiz.__init__ injeta JsonQuestionFactory()
#                   repository.py → QuestionRepository chama factory.load(source)
# ══════════════════════════════════════════════════════════════════════════
import json
from abc import ABC, abstractmethod
from typing import TypedDict

from models import Category, Difficulty, Option, Question


class QuestionFactory(ABC):
    """Criador abstrato (Factory Method).

    Cada subclasse sabe ler a sua própria fonte de dados e produzir as
    questões. A interface não conhece o formato da fonte (JSON, CSV, API...),
    então adicionar uma nova origem é só criar uma nova subclasse.
    """

    @abstractmethod
    def load(self, source: str) -> list[Question]:
        ...


# Formato cru do quiz.json — detalhe interno da JsonQuestionFactory.
class _OptionData(TypedDict):
    text: str
    is_correct: bool


class _QuestionData(TypedDict):
    id: int
    category: str
    pattern_name: str
    difficulty: int
    question: str
    options: list[_OptionData]
    explanation: str
    hint: str
    source: str


class JsonQuestionFactory(QuestionFactory):
    """Criador concreto: lê e interpreta o formato do quiz.json."""

    def load(self, source: str) -> list[Question]:
        with open(source, encoding="utf-8") as f:
            data = json.load(f)
        return [self._build_question(raw) for raw in data["quiz"]["questions"]]

    def _build_question(self, raw: _QuestionData) -> Question:
        return Question(
            id=raw["id"],
            category=Category(raw["category"]),
            pattern_name=raw["pattern_name"],
            difficulty=Difficulty(raw["difficulty"]),
            question=raw["question"],
            options=[self._build_option(o) for o in raw["options"]],
            explanation=raw["explanation"],
            hint=raw["hint"],
            source=raw["source"],
        )

    def _build_option(self, raw: _OptionData) -> Option:
        return Option(text=raw["text"], is_correct=raw["is_correct"])
