import sys
from PyQt6.QtWidgets import QApplication
from core.logger import logger
from db.database import criar_banco
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    logger.info("Iniciando aplicação...")

    criar_banco()

    app = QApplication(sys.argv)
    app.setApplicationName("Cielo Links")

    # Tela de identificação
    login = LoginWindow()
    if login.exec() != LoginWindow.DialogCode.Accepted:
        logger.info("Login cancelado. Encerrando.")
        sys.exit(0)

    usuario = login.usuario_selecionado
    logger.info(f"Sessão iniciada por: {usuario}")

    # Janela principal com o usuário identificado
    window = MainWindow(usuario=usuario)
    window.show()

    logger.info("Janela principal exibida.")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()