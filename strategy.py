# ══════════════════════════════════════════════════════════════════════════
# PADRÃO: Strategy (Comportamental)
#   DEFINIDO aqui:  SelectionStrategy (abstrata) + 3 estratégias concretas
#                   (Random / Sequential / DifficultyProgression)
#   USADO em:       builder.py → QuizBuilder.build() chama self._strategy.select()
#                   escolhida na UI (template_method_screens.py) e no terminal
#                   (template_method_runner.py)
# ══════════════════════════════════════════════════════════════════════════
import random
from abc import ABC, abstractmethod

from models import Question


class SelectionStrategy(ABC):
    # Estratégia de seleção/ordenação das questões de uma sessão de quiz.

    @abstractmethod
    def select(self, questions: list[Question]) -> list[Question]:
        ...


class RandomSelection(SelectionStrategy):
    # Embaralha as questões. Trabalha sobre uma cópia (não muta a entrada).

    def select(self, questions: list[Question]) -> list[Question]:
        result = list(questions)
        random.shuffle(result)
        return result


class SequentialSelection(SelectionStrategy):
    # Mantém a ordem original (por id).

    def select(self, questions: list[Question]) -> list[Question]:
        return sorted(questions, key=lambda q: q.id)


class DifficultyProgressionSelection(SelectionStrategy):
    # Ordena da mais fácil para a mais difícil.

    def select(self, questions: list[Question]) -> list[Question]:
        return sorted(questions, key=lambda q: (q.difficulty, q.id))
