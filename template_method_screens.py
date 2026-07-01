# ══════════════════════════════════════════════════════════════════════════
# PADRÃO: Template Method (Comportamental) — aplicação no frontend STREAMLIT
#   DEFINIDO aqui:  Screen.render() fixa a estrutura de uma tela
#                   (header → body → controls)
#   USADO em:       ConfigScreen / QuestionScreen / ResultScreen implementam
#                   os passos abstratos
#   (2ª aplicação do mesmo padrão está em template_method_runner.py)
# ══════════════════════════════════════════════════════════════════════════
import random
from abc import ABC, abstractmethod

import streamlit as st

from facade import Quiz
from builder import QuizSession
from models import Category, Difficulty
from strategy import (
    DifficultyProgressionSelection,
    RandomSelection,
    SequentialSelection,
)

# Mapas de rótulo -> enum/estratégia (sem valores mágicos espalhados pela UI).
DIFFICULTY_OPTIONS = {"Todas": None, **{d.label: d for d in Difficulty}}
CATEGORY_OPTIONS = {"Todas": None, **{c.label: c for c in Category}}
STRATEGY_OPTIONS = {
    "Aleatório": RandomSelection,
    "Sequencial": SequentialSelection,
    "Progressivo (fácil → difícil)": DifficultyProgressionSelection,
}


def _start(session: QuizSession) -> None:
    st.session_state.phase = "running"
    st.session_state.session = session
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.answered = False
    st.session_state.option_order = {}


def _reset() -> None:
    st.session_state.phase = "config"


def _shuffled_options(index: int):
    # Mantém a ordem das alternativas estável entre re-execuções da mesma questão.
    order = st.session_state.option_order
    if index not in order:
        options = list(st.session_state.session.questions[index].options)
        random.shuffle(options)
        order[index] = options
    return order[index]


class Screen(ABC):
    """Template Method: estrutura comum de uma tela (cabeçalho → corpo → controles).

    `render` é o esqueleto fixo; cada fase do app implementa os passos.
    """

    def __init__(self, quiz: Quiz):
        self._quiz = quiz

    # ----------------------- Template Method -----------------------
    def render(self) -> None:
        self.header()
        self.body()
        self.controls()

    # hook com comportamento padrão (pode ser sobrescrito)
    def header(self) -> None:
        pass

    @abstractmethod
    def body(self) -> None:
        ...

    @abstractmethod
    def controls(self) -> None:
        ...


class ConfigScreen(Screen):
    def header(self) -> None:
        st.title("Quiz — Padrões de Projeto")
        st.caption("Configure a sessão e clique em iniciar.")

    def body(self) -> None:
        self._difficulty_label = st.selectbox("Dificuldade", list(DIFFICULTY_OPTIONS))
        self._category_label = st.selectbox("Categoria", list(CATEGORY_OPTIONS))
        self._strategy_label = st.selectbox("Ordem das questões", list(STRATEGY_OPTIONS))

        self._available = self._quiz.contar(
            DIFFICULTY_OPTIONS[self._difficulty_label],
            CATEGORY_OPTIONS[self._category_label],
        )
        st.info(f"{self._available} questões disponíveis com os filtros atuais.")

        self._limit = None
        if self._available > 1:
            self._limit = st.slider(
                "Quantidade de questões",
                min_value=1,
                max_value=self._available,
                value=min(10, self._available),
            )

    def controls(self) -> None:
        if st.button("Iniciar quiz", type="primary", disabled=self._available == 0):
            strategy = STRATEGY_OPTIONS[self._strategy_label]()
            session = self._quiz.iniciar(
                DIFFICULTY_OPTIONS[self._difficulty_label],
                CATEGORY_OPTIONS[self._category_label],
                strategy,
                self._limit,
            )
            _start(session)
            st.rerun()


class QuestionScreen(Screen):
    def header(self) -> None:
        session = st.session_state.session
        index = st.session_state.index
        st.progress(index / session.total, text=f"Questão {index + 1} de {session.total}")
        question = session.questions[index]
        st.caption(f"{question.category.label} — {question.difficulty.label}")

    def body(self) -> None:
        index = st.session_state.index
        question = st.session_state.session.questions[index]
        st.subheader(question.question)

        options = _shuffled_options(index)
        labels = [o.text for o in options]
        self._choice = st.radio("Escolha uma alternativa:", labels, key=f"choice_{index}")

        with st.expander("💡 Ver dica"):
            st.write(question.hint)

        if st.session_state.answered:
            selected = options[labels.index(self._choice)]
            if selected.is_correct:
                st.success("✓ Correto!")
            else:
                correct = next(o.text for o in options if o.is_correct)
                st.error(f"✗ Incorreto. Resposta correta: {correct}")
            st.info(f"📖 {question.explanation}")
            st.markdown(f"🔗 [Saiba mais]({question.source})")

    def controls(self) -> None:
        session = st.session_state.session
        index = st.session_state.index
        options = _shuffled_options(index)
        labels = [o.text for o in options]

        if not st.session_state.answered:
            if st.button("Responder", type="primary"):
                st.session_state.answered = True
                selected = options[labels.index(self._choice)]
                if selected.is_correct:
                    st.session_state.score += 1
                st.rerun()
            return

        is_last = index + 1 >= session.total
        if st.button("Ver resultado" if is_last else "Próxima questão", type="primary"):
            if is_last:
                st.session_state.phase = "finished"
            else:
                st.session_state.index += 1
                st.session_state.answered = False
            st.rerun()


class ResultScreen(Screen):
    def header(self) -> None:
        st.title("Resultado")

    def body(self) -> None:
        session = st.session_state.session
        correct = st.session_state.score
        total = session.total
        percentage = (correct / total) * 100 if total else 0

        st.metric("Acertos", f"{correct}/{total}", f"{percentage:.0f}%")
        if percentage == 100:
            st.success("Excelente! Acertou tudo!")
        elif percentage >= 70:
            st.success("Bom trabalho!")
        elif percentage >= 50:
            st.warning("Pode melhorar. Revise os padrões que errou.")
        else:
            st.error("Recomendamos revisar o material antes de tentar novamente.")

    def controls(self) -> None:
        if st.button("Jogar novamente", type="primary"):
            _reset()
            st.rerun()
