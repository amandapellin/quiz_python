# ══════════════════════════════════════════════════════════════════════════
# PADRÃO: Template Method (Comportamental) — aplicação no modo TERMINAL
#   DEFINIDO aqui:  QuizRunner.run() fixa o esqueleto da partida
#                   (intro → config → laço de questões → resultado)
#   USADO em:       TerminalQuizRunner implementa os passos abstratos (print/input)
#   (2ª aplicação do mesmo padrão está em template_method_screens.py)
# ══════════════════════════════════════════════════════════════════════════
import random
from abc import ABC, abstractmethod

from facade import Quiz
from models import Category, Difficulty, Option, Question
from strategy import (
    DifficultyProgressionSelection,
    RandomSelection,
    SelectionStrategy,
    SequentialSelection,
)


class QuizRunner(ABC):
    """Template Method: define o esqueleto fixo de uma partida de quiz.

    O fluxo (configurar → perguntar cada questão → resultado) é igual em
    qualquer modo. Os passos de entrada/saída são abstratos e cada subclasse
    (terminal, etc.) os implementa do seu jeito.
    """

    def __init__(self, quiz: Quiz):
        self._quiz = quiz

    # ----------------------- Template Method -----------------------
    def run(self) -> None:
        self.show_intro()
        difficulty, category, strategy, limit = self.choose_config()
        session = self._quiz.iniciar(difficulty, category, strategy, limit)

        if session.total == 0:
            self.show_empty()
            return

        score = 0
        for number, question in enumerate(session.questions, start=1):
            self.present_question(question, number, session.total)
            selected = self.read_answer(question)
            is_correct = selected.is_correct
            if is_correct:
                score += 1
            self.show_feedback(question, is_correct)

        self.show_result(score, session.total)

    # ----------------- hooks com comportamento padrão -----------------
    def show_intro(self) -> None:
        pass

    def show_empty(self) -> None:
        pass

    # ----------------- passos abstratos (variam por modo) -----------------
    @abstractmethod
    def choose_config(
        self,
    ) -> tuple[Difficulty | None, Category | None, SelectionStrategy | None, int | None]:
        ...

    @abstractmethod
    def present_question(self, question: Question, number: int, total: int) -> None:
        ...

    @abstractmethod
    def read_answer(self, question: Question) -> Option:
        ...

    @abstractmethod
    def show_feedback(self, question: Question, is_correct: bool) -> None:
        ...

    @abstractmethod
    def show_result(self, score: int, total: int) -> None:
        ...


class TerminalQuizRunner(QuizRunner):
    """Implementa os passos do quiz para o terminal (print/input)."""

    LABELS = ["A", "B", "C", "D"]

    def __init__(self, quiz: Quiz):
        super().__init__(quiz)
        self._current_options: list[Option] = []

    def show_intro(self) -> None:
        print("\n==============================")
        print("   Quiz — Padrões de Projeto  ")
        print("==============================")

    def show_empty(self) -> None:
        print("\nNenhuma questão encontrada para os filtros selecionados.")

    def choose_config(self):
        difficulty = self._choose_from(
            "Selecione a dificuldade:",
            [
                (Difficulty.EASY.label, Difficulty.EASY),
                (Difficulty.MEDIUM.label, Difficulty.MEDIUM),
                (Difficulty.HARD.label, Difficulty.HARD),
                ("Todas", None),
            ],
        )
        category = self._choose_from(
            "Selecione a categoria:",
            [
                (Category.CREATIONAL.label, Category.CREATIONAL),
                (Category.STRUCTURAL.label, Category.STRUCTURAL),
                (Category.BEHAVIORAL.label, Category.BEHAVIORAL),
                ("Todas", None),
            ],
        )
        strategy = self._choose_from(
            "Selecione a ordem das questões:",
            [
                ("Aleatório", RandomSelection()),
                ("Sequencial", SequentialSelection()),
                ("Progressivo (fácil → difícil)", DifficultyProgressionSelection()),
            ],
        )
        limit = self._choose_limit(difficulty, category)
        return difficulty, category, strategy, limit

    def present_question(self, question: Question, number: int, total: int) -> None:
        print(f"\n[{number}/{total}] ({question.category.label} — {question.difficulty.label})")
        print(f"\n{question.question}\n")

        self._current_options = list(question.options)
        random.shuffle(self._current_options)
        for label, option in zip(self.LABELS, self._current_options):
            print(f"  {label}) {option.text}")
        print("\n  H) Ver dica")

    def read_answer(self, question: Question) -> Option:
        valid = self.LABELS[: len(self._current_options)]
        while True:
            answer = input("\nResposta: ").strip().upper()
            if answer == "H":
                print(f"\n  💡 Dica: {question.hint}")
                continue
            if answer in valid:
                return self._current_options[self.LABELS.index(answer)]
            print("  Opção inválida. Tente novamente.")

    def show_feedback(self, question: Question, is_correct: bool) -> None:
        if is_correct:
            print("\n  ✓ Correto!")
        else:
            correct_text = next(o.text for o in question.options if o.is_correct)
            print(f"\n  ✗ Incorreto. A resposta correta era: {correct_text}")
            print(f"\n  📖 {question.explanation}")
            print(f"\n  🔗 Saiba mais: {question.source}")

    def show_result(self, score: int, total: int) -> None:
        percentage = (score / total) * 100
        print("\n" + "=" * 40)
        print(f"  Resultado: {score}/{total} ({percentage:.0f}%)")
        if percentage == 100:
            print("  Excelente! Acertou tudo!")
        elif percentage >= 70:
            print("  Bom trabalho!")
        elif percentage >= 50:
            print("  Pode melhorar. Revise os padrões que errou.")
        else:
            print("  Recomendamos revisar o material antes de tentar novamente.")
        print("=" * 40)

    # ----------------------- auxiliares de menu -----------------------
    def _choose_from(self, title: str, options: list[tuple[str, object]]):
        print(f"\n{title}")
        for i, (label, _) in enumerate(options, start=1):
            print(f"  {i}. {label}")
        while True:
            choice = input("\nEscolha: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(options):
                return options[int(choice) - 1][1]
            print("Opção inválida. Tente novamente.")

    def _choose_limit(self, difficulty, category) -> int | None:
        available = self._quiz.contar(difficulty, category)
        print(f"\n{available} questão(ões) disponível(is) com esses filtros.")
        if available <= 1:
            return None
        while True:
            raw = input(f"Quantas questões? (1-{available}, Enter = todas): ").strip()
            if raw == "":
                return None
            if raw.isdigit() and 1 <= int(raw) <= available:
                return int(raw)
            print("Quantidade inválida. Tente novamente.")
