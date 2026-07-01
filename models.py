from dataclasses import dataclass
from enum import Enum, IntEnum


class Category(Enum):
    CREATIONAL = "creational"
    STRUCTURAL = "structural"
    BEHAVIORAL = "behavioral"

    @property
    def label(self) -> str:
        return {
            Category.CREATIONAL: "Criacionais",
            Category.STRUCTURAL: "Estruturais",
            Category.BEHAVIORAL: "Comportamentais",
        }[self]


class Difficulty(IntEnum):
    EASY = 1
    MEDIUM = 2
    HARD = 3

    @property
    def label(self) -> str:
        return {
            Difficulty.EASY: "Fácil",
            Difficulty.MEDIUM: "Intermediário",
            Difficulty.HARD: "Difícil",
        }[self]


@dataclass
class Option:
    text: str
    is_correct: bool


@dataclass
class Question:
    id: int
    category: Category
    pattern_name: str
    difficulty: Difficulty
    question: str
    options: list[Option]
    explanation: str
    hint: str
    source: str
