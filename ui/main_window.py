import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QApplication, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QIcon
from core.config import APP_DIR

from core.logger import logger
from core.validacoes import (
    validar_order_number, validar_nome_produto,
    validar_descricao, validar_preco, validar_data_expiracao,
)
from db.database import get_connection
from services.pagamento import gerar_link

# ── Paleta ────────────────────────────────────────────────────────────────────
COR_FUNDO        = "#F5F7FA"
COR_CARD         = "#FFFFFF"
COR_HEADER       = "#1A2B4A"
COR_PRIMARIA     = "#0077CC"
COR_PRIMARIA_HOV = "#005FA3"
COR_ERRO         = "#E53935"
COR_SUCESSO      = "#2E7D32"
COR_BORDA        = "#DDE3EC"
COR_TEXTO        = "#1A2B4A"
COR_TEXTO_MUTED  = "#6B7A99"

STYLESHEET = f"""
    QMainWindow, QWidget {{
        background-color: {COR_FUNDO};
        color: {COR_TEXTO};
        font-family: 'Segoe UI', sans-serif;
        font-size: 13px;
    }}

    QTabWidget::pane {{
        border: 1px solid {COR_BORDA};
        border-radius: 8px;
        background: {COR_CARD};
    }}

    QTabBar::tab {{
        background: {COR_FUNDO};
        color: {COR_TEXTO_MUTED};
        padding: 10px 28px;
        border: 1px solid {COR_BORDA};
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        font-weight: 600;
        font-size: 13px;
    }}

    QTabBar::tab:selected {{
        background: {COR_CARD};
        color: {COR_PRIMARIA};
        border-bottom: 2px solid {COR_PRIMARIA};
    }}

    QLineEdit, QTextEdit {{
        background: {COR_CARD};
        border: 1.5px solid {COR_BORDA};
        border-radius: 6px;
        padding: 8px 10px;
        font-size: 13px;
        color: {COR_TEXTO};
    }}

    QLineEdit:focus, QTextEdit:focus {{
        border-color: {COR_PRIMARIA};
    }}

    QLineEdit[readOnly="true"] {{
        background: #EEF3F8;
        color: {COR_TEXTO_MUTED};
    }}

    QPushButton#btn_gerar {{
        background-color: {COR_PRIMARIA};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 700;
    }}

    QPushButton#btn_gerar:hover {{
        background-color: {COR_PRIMARIA_HOV};
    }}

    QPushButton#btn_gerar:disabled {{
        background-color: #A0B4C8;
    }}

    QPushButton#btn_copiar {{
        background-color: {COR_FUNDO};
        color: {COR_PRIMARIA};
        border: 1.5px solid {COR_PRIMARIA};
        border-radius: 6px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 600;
    }}

    QPushButton#btn_copiar:hover {{
        background-color: #E3EEF8;
    }}

    QTableWidget {{
        background: {COR_CARD};
        border: 1px solid {COR_BORDA};
        border-radius: 6px;
        gridline-color: {COR_BORDA};
        font-size: 12px;
    }}

    QTableWidget::item {{
        padding: 6px 10px;
    }}

    QTableWidget::item:selected {{
        background-color: #D6E8F7;
        color: {COR_TEXTO};
    }}

    QHeaderView::section {{
        background-color: {COR_FUNDO};
        color: {COR_TEXTO_MUTED};
        font-weight: 700;
        font-size: 12px;
        padding: 8px 10px;
        border: none;
        border-bottom: 1.5px solid {COR_BORDA};
    }}

    QLabel#label_erro {{
        color: {COR_ERRO};
        font-size: 12px;
    }}

    QLabel#label_status_ok {{
        color: {COR_SUCESSO};
        font-size: 12px;
        font-weight: 600;
    }}

    QLabel#label_header {{
        color: {COR_HEADER};
        font-size: 18px;
        font-weight: 700;
    }}

    QLabel#label_muted {{
        color: {COR_TEXTO_MUTED};
        font-size: 12px;
    }}

    QLabel#label_usuario {{
        color: {COR_PRIMARIA};
        font-size: 12px;
        font-weight: 600;
    }}

    QFrame#separador {{
        background: {COR_BORDA};
    }}
"""


# ── Worker thread para não travar a UI durante a chamada HTTP ─────────────────
class GerarLinkWorker(QThread):
    concluido = pyqtSignal(object)  # emite ResultadoLink

    def __init__(self, dados: dict):
        super().__init__()
        self.dados = dados

    def run(self):
        resultado = gerar_link(**self.dados)
        self.concluido.emit(resultado)


# ── Janela principal ──────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self, usuario: str):
        super().__init__()
        self.usuario = usuario

        self.setWindowTitle("Links de Pagamento · Cielo")
        self.setFixedSize(780, 660)
        self.setStyleSheet(STYLESHEET)

        # Ícone da janela e barra de tarefas
        icon_path = APP_DIR / "assets" / "icon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self._worker = None  # referência ao thread ativo

        central = QWidget()
        self.setCentralWidget(central)
        layout_root = QVBoxLayout(central)
        layout_root.setContentsMargins(20, 20, 20, 20)
        layout_root.setSpacing(12)

        # Cabeçalho: título à esquerda, usuário à direita
        linha_header = QHBoxLayout()

        col_titulo = QVBoxLayout()
        col_titulo.setSpacing(2)
        label_titulo = QLabel("Gerar Link de Pagamento")
        label_titulo.setObjectName("label_header")
        col_titulo.addWidget(label_titulo)
        label_sub = QLabel("Hotel Aconchego do Velho Chico")
        label_sub.setObjectName("label_muted")
        col_titulo.addWidget(label_sub)
        linha_header.addLayout(col_titulo)

        linha_header.addStretch()

        # Badge do usuário logado
        col_usuario = QVBoxLayout()
        col_usuario.setAlignment(Qt.AlignmentFlag.AlignRight)
        label_logado_como = QLabel("Usuário ativo")
        label_logado_como.setObjectName("label_muted")
        label_logado_como.setAlignment(Qt.AlignmentFlag.AlignRight)
        col_usuario.addWidget(label_logado_como)
        self.label_usuario = QLabel(f"👤 {self.usuario}")
        self.label_usuario.setObjectName("label_usuario")
        self.label_usuario.setAlignment(Qt.AlignmentFlag.AlignRight)
        col_usuario.addWidget(self.label_usuario)
        linha_header.addLayout(col_usuario)

        layout_root.addLayout(linha_header)

        sep = QFrame()
        sep.setObjectName("separador")
        sep.setFixedHeight(1)
        layout_root.addWidget(sep)

        # Abas
        self.tabs = QTabWidget()
        layout_root.addWidget(self.tabs)

        self.tabs.addTab(self._build_aba_formulario(), "Novo Link")
        self.tabs.addTab(self._build_aba_historico(), "Histórico")

        self.tabs.currentChanged.connect(self._on_tab_changed)

    # ── Aba Formulário ────────────────────────────────────────────────────────
    def _build_aba_formulario(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(4)

        # Linha 1: Nome do Produto | Número do Pedido
        linha1 = QHBoxLayout()
        linha1.setSpacing(12)

        col_nome = QVBoxLayout()
        col_nome.setSpacing(3)
        col_nome.addWidget(self._label_campo("Nome do Produto *"))
        self.entry_nome = QLineEdit()
        self.entry_nome.setPlaceholderText("ex: Diária Standard")
        self.entry_nome.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        col_nome.addWidget(self.entry_nome)
        self.erro_nome = self._label_erro()
        col_nome.addWidget(self.erro_nome)

        col_order = QVBoxLayout()
        col_order.setSpacing(3)
        col_order.addWidget(self._label_campo("Número do Pedido"))
        self.entry_order = QLineEdit()
        self.entry_order.setPlaceholderText("ex: PED001 (opcional)")
        self.entry_order.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        col_order.addWidget(self.entry_order)
        self.erro_order = self._label_erro()
        col_order.addWidget(self.erro_order)

        linha1.addLayout(col_nome)
        linha1.addLayout(col_order)
        layout.addLayout(linha1)
        layout.addSpacing(6)

        # Linha 2: Preço | Data de Expiração
        linha2 = QHBoxLayout()
        linha2.setSpacing(12)

        col_preco = QVBoxLayout()
        col_preco.setSpacing(3)
        col_preco.addWidget(self._label_campo("Preço (R$) *"))
        self.entry_preco = QLineEdit()
        self.entry_preco.setPlaceholderText("ex: 350,00")
        self.entry_preco.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        col_preco.addWidget(self.entry_preco)
        self.erro_preco = self._label_erro()
        col_preco.addWidget(self.erro_preco)

        col_exp = QVBoxLayout()
        col_exp.setSpacing(3)
        col_exp.addWidget(self._label_campo("Expira em *"))
        self.entry_exp = QLineEdit()
        self.entry_exp.setText(
            (datetime.date.today() + datetime.timedelta(days=7)).isoformat()
        )
        self.entry_exp.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        col_exp.addWidget(self.entry_exp)
        self.erro_exp = self._label_erro()
        col_exp.addWidget(self.erro_exp)

        linha2.addLayout(col_preco)
        linha2.addLayout(col_exp)
        layout.addLayout(linha2)
        layout.addSpacing(6)

        # Descrição
        layout.addWidget(self._label_campo("Descrição"))
        self.entry_desc = QTextEdit()
        self.entry_desc.setPlaceholderText("Detalhes do serviço ou hospedagem (opcional, máx. 256 caracteres)")
        self.entry_desc.setFixedHeight(72)
        layout.addWidget(self.entry_desc)
        self.erro_desc = self._label_erro()
        layout.addWidget(self.erro_desc)
        layout.addSpacing(10)

        # Botão gerar
        self.btn_gerar = QPushButton("Gerar Link de Pagamento")
        self.btn_gerar.setObjectName("btn_gerar")
        self.btn_gerar.setFixedHeight(42)
        self.btn_gerar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_gerar.clicked.connect(self._on_gerar)
        layout.addWidget(self.btn_gerar)
        layout.addSpacing(10)

        # Campo de link gerado + botão copiar
        layout.addWidget(self._label_campo("Link gerado"))
        linha_link = QHBoxLayout()
        linha_link.setSpacing(8)
        self.entry_link = QLineEdit()
        self.entry_link.setReadOnly(True)
        self.entry_link.setPlaceholderText("O link aparecerá aqui após a geração...")
        linha_link.addWidget(self.entry_link)

        self.btn_copiar = QPushButton("Copiar")
        self.btn_copiar.setObjectName("btn_copiar")
        self.btn_copiar.setFixedWidth(90)
        self.btn_copiar.setFixedHeight(38)
        self.btn_copiar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_copiar.clicked.connect(self._on_copiar)
        linha_link.addWidget(self.btn_copiar)
        layout.addLayout(linha_link)

        self.label_status = QLabel("")
        self.label_status.setObjectName("label_status_ok")
        layout.addWidget(self.label_status)

        layout.addStretch()
        return aba

    # ── Aba Histórico ─────────────────────────────────────────────────────────
    def _build_aba_historico(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(7)
        self.tabela.setHorizontalHeaderLabels([
            "Pedido", "Produto", "Preço", "Expira em", "Criado por", "Gerado em", "Link"
        ])
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.setStyleSheet("alternate-background-color: #F0F4FA;")
        layout.addWidget(self.tabela)

        btn_atualizar = QPushButton("↻  Atualizar histórico")
        btn_atualizar.setObjectName("btn_copiar")
        btn_atualizar.setFixedHeight(36)
        btn_atualizar.clicked.connect(self._carregar_historico)
        layout.addWidget(btn_atualizar, alignment=Qt.AlignmentFlag.AlignRight)

        return aba

    # ── Helpers de UI ─────────────────────────────────────────────────────────
    def _label_campo(self, texto: str) -> QLabel:
        lbl = QLabel(texto)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        return lbl

    def _label_erro(self) -> QLabel:
        lbl = QLabel("")
        lbl.setObjectName("label_erro")
        lbl.setStyleSheet(f"color: {COR_ERRO}; font-size: 11px;")
        lbl.setFixedHeight(16)
        return lbl

    def _limpar_erros(self):
        for lbl in [self.erro_nome, self.erro_order, self.erro_preco,
                    self.erro_exp, self.erro_desc]:
            lbl.setText("")
        self.label_status.setText("")

    # ── Slots ─────────────────────────────────────────────────────────────────
    def _on_gerar(self):
        self._limpar_erros()

        order_number = self.entry_order.text().strip()
        nome_produto = self.entry_nome.text().strip()
        descricao    = self.entry_desc.toPlainText().strip()
        preco        = self.entry_preco.text().strip()
        data_exp     = self.entry_exp.text().strip()

        erros = False

        r = validar_order_number(order_number)
        if not r.valido:
            self.erro_order.setText(r.mensagem)
            erros = True

        r = validar_nome_produto(nome_produto)
        if not r.valido:
            self.erro_nome.setText(r.mensagem)
            erros = True

        r = validar_descricao(descricao)
        if not r.valido:
            self.erro_desc.setText(r.mensagem)
            erros = True

        r = validar_preco(preco)
        if not r.valido:
            self.erro_preco.setText(r.mensagem)
            erros = True

        r = validar_data_expiracao(data_exp)
        if not r.valido:
            self.erro_exp.setText(r.mensagem)
            erros = True

        if erros:
            return

        # Dispara geração em thread separada
        self.btn_gerar.setEnabled(False)
        self.btn_gerar.setText("Gerando...")
        self.entry_link.clear()

        dados = dict(
            order_number=order_number,
            nome_produto=nome_produto,
            descricao=descricao,
            preco=preco,
            data_expiracao=data_exp,
            criado_por=self.usuario,
        )
        self._worker = GerarLinkWorker(dados)
        self._worker.concluido.connect(self._on_link_gerado)
        self._worker.start()

    def _on_link_gerado(self, resultado):
        self.btn_gerar.setEnabled(True)
        self.btn_gerar.setText("Gerar Link de Pagamento")

        if resultado.sucesso:
            self.entry_link.setText(resultado.link)
            self.label_status.setStyleSheet(f"color: {COR_SUCESSO}; font-size: 12px; font-weight: 600;")
            self.label_status.setText("✓ Link gerado com sucesso!")
            logger.info(f"Link exibido na interface: {resultado.link}")
        else:
            self.label_status.setStyleSheet(f"color: {COR_ERRO}; font-size: 12px;")
            self.label_status.setText(f"✕ {resultado.mensagem}")
            logger.error(f"Falha ao gerar link: {resultado.mensagem}")

    def _on_copiar(self):
        link = self.entry_link.text()
        if not link:
            return
        QApplication.clipboard().setText(link)
        self.btn_copiar.setText("✓ Copiado!")
        QTimer.singleShot(2000, lambda: self.btn_copiar.setText("Copiar"))

    def _on_tab_changed(self, index: int):
        if index == 1:
            self._carregar_historico()

    def _carregar_historico(self):
        try:
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT order_number, nome_produto, preco, data_expiracao,
                           criado_por, gerado_em, link
                    FROM historico_links
                    ORDER BY gerado_em DESC
                    LIMIT 100
                """)
                rows = cursor.fetchall()
        except Exception as e:
            logger.error(f"Erro ao carregar histórico: {e}")
            return

        import datetime as dt
        self.tabela.setRowCount(len(rows))
        for i, row in enumerate(rows):
            gerado_fmt = dt.datetime.fromtimestamp(row["gerado_em"]).strftime("%d/%m/%Y %H:%M")
            preco_fmt  = f"R$ {row['preco']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

            self.tabela.setItem(i, 0, QTableWidgetItem(row["order_number"] or "—"))
            self.tabela.setItem(i, 1, QTableWidgetItem(row["nome_produto"]))
            self.tabela.setItem(i, 2, QTableWidgetItem(preco_fmt))
            self.tabela.setItem(i, 3, QTableWidgetItem(row["data_expiracao"]))
            self.tabela.setItem(i, 4, QTableWidgetItem(row["criado_por"] or "—"))
            self.tabela.setItem(i, 5, QTableWidgetItem(gerado_fmt))
            self.tabela.setItem(i, 6, QTableWidgetItem(row["link"]))

        logger.debug(f"Histórico carregado: {len(rows)} registro(s).")