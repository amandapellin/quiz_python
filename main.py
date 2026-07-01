import subprocess
import sys

from facade import Quiz
from template_method_runner import TerminalQuizRunner


def main() -> None:
    print("\n==============================")
    print("   Quiz — Padrões de Projeto  ")
    print("==============================")
    print("\nComo deseja jogar?")
    print("  1. Terminal")
    print("  2. Interface gráfica (navegador)")

    while True:
        choice = input("\nEscolha: ").strip()
        if choice == "1":
            TerminalQuizRunner(Quiz()).run()
            return
        if choice == "2":
            # Usa o mesmo Python do ambiente (venv) para iniciar o servidor Streamlit.
            subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
            return
        print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
