from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QLineEdit, QFrame,
    QMessageBox, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap

from core.config import APP_DIR
from core.logger import logger
from db.database import listar_usuarios, adicionar_usuario, remover_usuario

# ── Paleta (mesma da main_window) ─────────────────────────────────────────────
COR_FUNDO        = "#F5F7FA"
COR_CARD         = "#FFFFFF"
COR_HEADER       = "#1A2B4A"
COR_PRIMARIA     = "#0077CC"
COR_PRIMARIA_HOV = "#005FA3"
COR_ERRO         = "#E53935"
COR_BORDA        = "#DDE3EC"
COR_TEXTO        = "#1A2B4A"
COR_TEXTO_MUTED  = "#6B7A99"

STYLESHEET = f"""
    QDialog, QWidget {{
        background-color: {COR_FUNDO};
        color: {COR_TEXTO};
        font-family: 'Segoe UI', sans-serif;
        font-size: 13px;
    }}

    QComboBox {{
        background: {COR_CARD};
        border: 1.5px solid {COR_BORDA};
        border-radius: 6px;
        padding: 8px 10px;
        font-size: 13px;
        color: {COR_TEXTO};
        min-height: 36px;
    }}

    QComboBox:focus {{
        border-color: {COR_PRIMARIA};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 28px;
    }}

    QComboBox QAbstractItemView {{
        background: {COR_CARD};
        border: 1px solid {COR_BORDA};
        border-radius: 4px;
        selection-background-color: #D6E8F7;
        selection-color: {COR_TEXTO};
        padding: 4px;
    }}

    QLineEdit {{
        background: {COR_CARD};
        border: 1.5px solid {COR_BORDA};
        border-radius: 6px;
        padding: 8px 10px;
        font-size: 13px;
        color: {COR_TEXTO};
        min-height: 36px;
    }}

    QLineEdit:focus {{
        border-color: {COR_PRIMARIA};
    }}

    QPushButton#btn_entrar {{
        background-color: {COR_PRIMARIA};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 700;
        min-height: 42px;
    }}

    QPushButton#btn_entrar:hover {{
        background-color: {COR_PRIMARIA_HOV};
    }}

    QPushButton#btn_entrar:disabled {{
        background-color: #A0B4C8;
    }}

    QPushButton#btn_secundario {{
        background-color: {COR_FUNDO};
        color: {COR_PRIMARIA};
        border: 1.5px solid {COR_PRIMARIA};
        border-radius: 6px;
        padding: 6px 14px;
        font-size: 12px;
        font-weight: 600;
        min-height: 32px;
    }}

    QPushButton#btn_secundario:hover {{
        background-color: #E3EEF8;
    }}

    QPushButton#btn_perigo {{
        background-color: {COR_FUNDO};
        color: {COR_ERRO};
        border: 1.5px solid {COR_ERRO};
        border-radius: 6px;
        padding: 6px 14px;
        font-size: 12px;
        font-weight: 600;
        min-height: 32px;
    }}

    QPushButton#btn_perigo:hover {{
        background-color: #FDECEA;
    }}

    QFrame#separador {{
        background: {COR_BORDA};
    }}

    QLabel#label_titulo {{
        color: {COR_HEADER};
        font-size: 20px;
        font-weight: 700;
    }}

    QLabel#label_subtitulo {{
        color: {COR_TEXTO_MUTED};
        font-size: 12px;
    }}

    QLabel#label_secao {{
        color: {COR_TEXTO_MUTED};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
    }}

    QLabel#label_erro {{
        color: {COR_ERRO};
        font-size: 11px;
    }}
"""


class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cielo Links — Identificação")
        self.setFixedSize(520, 600)
        self.setStyleSheet(STYLESHEET)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        # Ícone
        icon_path = APP_DIR / "assets" / "icon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self.usuario_selecionado: str | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 36, 40, 36)
        layout.setSpacing(0)

        # Logo (se existir)
        logo_path = APP_DIR / "assets" / "icon.png"
        if logo_path.exists():
            label_logo = QLabel()
            pixmap = QPixmap(str(logo_path)).scaled(
                56, 56,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            label_logo.setPixmap(pixmap)
            label_logo.setAlignment(Qt.AlignmentFlag.AlignLeft)
            layout.addWidget(label_logo)
            layout.addSpacing(12)

        # Título
        label_titulo = QLabel("Quem está usando?")
        label_titulo.setObjectName("label_titulo")
        layout.addWidget(label_titulo)

        label_sub = QLabel("Hotel Aconchego do Velho Chico")
        label_sub.setObjectName("label_subtitulo")
        layout.addWidget(label_sub)

        layout.addSpacing(24)

        sep = QFrame()
        sep.setObjectName("separador")
        sep.setFixedHeight(1)
        layout.addWidget(sep)

        layout.addSpacing(24)

        # Seleção de usuário
        label_secao = QLabel("SELECIONE SEU NOME")
        label_secao.setObjectName("label_secao")
        layout.addWidget(label_secao)
        layout.addSpacing(8)

        self.combo_usuarios = QComboBox()
        self.combo_usuarios.setPlaceholderText("— escolha seu nome —")
        self.combo_usuarios.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.combo_usuarios)

        layout.addSpacing(16)

        # Botão entrar
        self.btn_entrar = QPushButton("Entrar")
        self.btn_entrar.setObjectName("btn_entrar")
        self.btn_entrar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_entrar.clicked.connect(self._on_entrar)
        layout.addWidget(self.btn_entrar)

        layout.addSpacing(24)

        sep2 = QFrame()
        sep2.setObjectName("separador")
        sep2.setFixedHeight(1)
        layout.addWidget(sep2)

        layout.addSpacing(16)

        # Seção gerenciar usuários
        label_gerenciar = QLabel("GERENCIAR USUÁRIOS")
        label_gerenciar.setObjectName("label_secao")
        layout.addWidget(label_gerenciar)
        layout.addSpacing(8)

        linha_novo = QHBoxLayout()
        linha_novo.setSpacing(8)
        self.entry_novo = QLineEdit()
        self.entry_novo.setPlaceholderText("Novo nome...")
        self.entry_novo.returnPressed.connect(self._on_adicionar)
        linha_novo.addWidget(self.entry_novo)

        btn_adicionar = QPushButton("Adicionar")
        btn_adicionar.setObjectName("btn_secundario")
        btn_adicionar.setFixedWidth(110)
        btn_adicionar.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_adicionar.clicked.connect(self._on_adicionar)
        linha_novo.addWidget(btn_adicionar)
        layout.addLayout(linha_novo)

        layout.addSpacing(8)

        btn_remover = QPushButton("Remover usuário selecionado")
        btn_remover.setObjectName("btn_perigo")
        btn_remover.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_remover.clicked.connect(self._on_remover)
        layout.addWidget(btn_remover)

        self.label_erro = QLabel("")
        self.label_erro.setObjectName("label_erro")
        self.label_erro.setFixedHeight(18)
        layout.addSpacing(6)
        layout.addWidget(self.label_erro)

        layout.addStretch()

        self._carregar_usuarios()

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _carregar_usuarios(self):
        self.combo_usuarios.clear()
        usuarios = listar_usuarios()
        for nome in usuarios:
            self.combo_usuarios.addItem(nome)
        if not usuarios:
            self.combo_usuarios.setPlaceholderText("— nenhum usuário cadastrado —")

    def _limpar_erro(self):
        self.label_erro.setText("")

    # ── Slots ─────────────────────────────────────────────────────────────────
    def _on_entrar(self):
        nome = self.combo_usuarios.currentText().strip()
        if not nome:
            self.label_erro.setText("Selecione seu nome antes de entrar.")
            return
        self.usuario_selecionado = nome
        logger.info(f"Usuário identificado: {nome}")
        self.accept()

    def _on_adicionar(self):
        self._limpar_erro()
        nome = self.entry_novo.text().strip()
        if not nome:
            self.label_erro.setText("Digite um nome para adicionar.")
            return
        if len(nome) > 60:
            self.label_erro.setText("Nome muito longo (máx. 60 caracteres).")
            return
        inserido = adicionar_usuario(nome)
        if inserido:
            self.entry_novo.clear()
            self._carregar_usuarios()
            # Seleciona o recém-adicionado no combo
            idx = self.combo_usuarios.findText(nome)
            if idx >= 0:
                self.combo_usuarios.setCurrentIndex(idx)
        else:
            self.label_erro.setText(f"'{nome}' já está cadastrado.")

    def _on_remover(self):
        self._limpar_erro()
        nome = self.combo_usuarios.currentText().strip()
        if not nome:
            self.label_erro.setText("Selecione um usuário para remover.")
            return

        confirm = QMessageBox.question(
            self,
            "Confirmar remoção",
            f"Remover '{nome}' da lista de usuários?\n\nOs links gerados por ele serão mantidos no histórico.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            remover_usuario(nome)
            self._carregar_usuarios()
            logger.info(f"Usuário '{nome}' removido.")