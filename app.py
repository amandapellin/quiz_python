import streamlit as st

from facade import Quiz
from template_method_screens import ConfigScreen, QuestionScreen, ResultScreen


@st.cache_resource
def get_quiz() -> Quiz:
    # Instância única gerida pelo Streamlit: evita reler o JSON a cada re-execução.
    return Quiz()


def main() -> None:
    st.set_page_config(page_title="Quiz — Padrões de Projeto", page_icon="🎯")
    quiz = get_quiz()

    phase = st.session_state.get("phase", "config")
    if phase == "running":
        QuestionScreen(quiz).render()
    elif phase == "finished":
        ResultScreen(quiz).render()
    else:
        ConfigScreen(quiz).render()


if __name__ == "__main__":
    main()
