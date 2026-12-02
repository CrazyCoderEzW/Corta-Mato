
"""Componentes visuais reutilizáveis (identidade gráfica Desporto Escolar).

Toda a aplicação usa este módulo como sistema de design: cores da marca,
cartões, botões, campos, tabelas, indicadores e mensagens.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import flet as ft

from ..utils import datas
from ..utils import logo as logo_util

# ---------------------------------------------------------------------------
# Identidade visual Desporto Escolar
# ---------------------------------------------------------------------------
VERMELHO = "#E1251B"
VERMELHO_ESCURO = "#B71C13"
VERDE = "#007A3D"
VERDE_ESCURO = "#045532"
VERDE_PROFUNDO = "#033A23"
VERDE_CLARO = "#E6F3EC"
VERDE_TEXTO = "#0B5C36"
AZUL = "#123B7A"
AMARELO = "#FFC72C"

#: Branco gelo: fundo das páginas e da área de conteúdo.
CINZA_FUNDO = "#F7F9F8"
CINZA_BORDA = "#E3EBE5"
CINZA_SUAVE = "#F2F6F3"
TEXTO = "#15211B"
TEXTO_SUAVE = "#5C6B62"
ERRO = "#B3261E"
AVISO = "#8A6100"

#: Ficheiro do logotipo (pasta `assets` do projeto).
LOGO = "desporto_escolar.png"

#: Emblema recortado, sem a legenda verde (para fundos escuros).
EMBLEMA = "desporto_escolar_emblema.png"

#: Logótipo na cor verde da marca, para fundos claros (gerado automaticamente).
LOGO_ESCURO = "desporto_escolar_escuro.png"

#: Pasta de recursos gráficos da aplicação.
PASTA_ASSETS = Path(__file__).resolve().parents[2] / "assets"

# Garante o logótipo sem fundo em `assets` (ver `cortamato/utils/logo.py`).
try:
    logo_util.instalar(PASTA_ASSETS, LOGO)
    logo_util.instalar_escuro(PASTA_ASSETS, LOGO, LOGO_ESCURO)
except Exception:  # noqa: BLE001 - o logótipo nunca deve impedir o arranque
    pass

#: Nomes aceites para a fotografia de fundo (basta colocar o ficheiro em `assets`).
NOMES_FUNDO = (
    "fundo_cortamato.jpg",
    "fundo_cortamato.jpeg",
    "fundo_cortamato.png",
    "fundo.jpg",
    "fundo.jpeg",
    "fundo.png",
)


def imagem_fundo() -> str | None:
    """Devolve o ficheiro de fundo disponível em `assets`, se existir."""
    for nome in NOMES_FUNDO:
        if (PASTA_ASSETS / nome).is_file():
            return nome
    return None


def fundo(src: str, opacidade: float = 0.35) -> ft.DecorationImage:
    """Fotografia de fundo esbatida sobre a cor do contentor (efeito de tonalidade)."""
    return ft.DecorationImage(
        src=src,
        fit=ft.ImageFit.COVER,
        opacity=opacidade,
        alignment=ft.Alignment(0, 0),
    )

SOMBRA = ft.BoxShadow(
    blur_radius=20,
    spread_radius=0,
    color="#0F033A23",
    offset=ft.Offset(0, 4),
)


def _tom(cor: str, alfa: str = "1A") -> str:
    """Devolve a cor com transparência (formato #AARRGGBB) para fundos suaves."""
    if cor.startswith("#") and len(cor) == 7:
        return f"#{alfa}{cor[1:]}"
    return cor


# ---------------------------------------------------------------------------
# Marca
# ---------------------------------------------------------------------------
def marca(altura: int = 54, fundo: str | None = "#FFFFFF", espaco: int = 10,
          raio: int = 12, largura: int | None = None) -> ft.Container:
    """Logotipo oficial do Desporto Escolar sobre fundo claro.

    Com `fundo=None` o logotipo é mostrado sem placa de fundo, para ficheiros
    PNG transparentes colocados diretamente sobre cartões claros.
    """
    return ft.Container(
        content=ft.Image(
            src=LOGO,
            height=altura,
            fit=ft.ImageFit.CONTAIN,
            semantics_label="Desporto Escolar",
        ),
        bgcolor=fundo,
        padding=espaco,
        width=largura,
        border_radius=raio,
        alignment=ft.Alignment(0, 0),
    )


# ---------------------------------------------------------------------------
# Tipografia
# ---------------------------------------------------------------------------
def titulo(texto: str) -> ft.Text:
    return ft.Text(texto, size=24, weight=ft.FontWeight.BOLD, color=TEXTO)


def subtitulo(texto: str) -> ft.Text:
    return ft.Text(texto, size=13, color=TEXTO_SUAVE)


def titulo_seccao(texto: str, icone=None, cor: str = VERDE) -> ft.Control:
    """Cabeçalho de cartão: ícone em destaque + título."""
    elementos: list[ft.Control] = []
    if icone is not None:
        elementos.append(
            ft.Container(
                content=ft.Icon(icone, size=16, color=cor),
                bgcolor=_tom(cor),
                width=28,
                height=28,
                border_radius=8,
                alignment=ft.Alignment(0, 0),
            )
        )
    elementos.append(
        ft.Text(texto, size=14, weight=ft.FontWeight.BOLD, color=TEXTO, expand=True)
    )
    return ft.Row(elementos, spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)


# ---------------------------------------------------------------------------
# Estrutura
# ---------------------------------------------------------------------------
def cartao(*controlos, expandir: bool = False, largura: int | None = None,
           visivel: bool = True, espacamento: int = 12, preenchimento: int = 16,
           col=None) -> ft.Container:
    grelha = {} if col is None else {"col": col}
    return ft.Container(
        # Com `expandir=True` o conteúdo estica na altura do cartão, para o
        # último bloco (normalmente uma lista) preencher o espaço livre.
        content=ft.Column(list(controlos), spacing=espacamento, tight=not expandir),
        bgcolor="#FFFFFF",
        padding=preenchimento,
        border=ft.border.all(1, CINZA_BORDA),
        border_radius=16,
        shadow=SOMBRA,
        expand=expandir,
        width=largura,
        visible=visivel,
        **grelha,
    )


def pagina(*controlos, mov: bool = False, espacamento: int = 12) -> ft.Column:
    """Coluna raiz de uma vista.

    No desktop a página não tem scroll: ocupa exatamente o ecrã e são os
    cartões com listas longas que rolam por dentro. No telemóvel, onde não há
    altura para tudo, a página rola normalmente.
    """
    return ft.Column(
        list(controlos),
        spacing=espacamento,
        scroll=ft.ScrollMode.AUTO if mov else None,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


def painel(*controlos, espacamento: int = 10) -> ft.Column:
    """Corpo de cartão que ocupa a altura disponível.

    O que não cabe (tabelas e listas longas) rola dentro do cartão, mantendo
    a página imóvel.
    """
    return ft.Column(
        list(controlos),
        spacing=espacamento,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )


def separador() -> ft.Divider:
    return ft.Divider(height=1, color=CINZA_BORDA)


def vazio(texto: str, icone=None) -> ft.Container:
    """Estado vazio para listas e tabelas sem registos."""
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icone or ft.Icons.INBOX_OUTLINED, size=18, color="#93A69A"),
                ft.Text(texto, size=12, color=TEXTO_SUAVE, expand=True),
            ],
            spacing=10,
        ),
        bgcolor=CINZA_SUAVE,
        border=ft.border.all(1, CINZA_BORDA),
        border_radius=10,
        padding=14,
    )


def etiqueta(texto: str, cor: str = VERDE) -> ft.Container:
    return ft.Container(
        content=ft.Text(texto, size=10, color="#FFFFFF", weight=ft.FontWeight.BOLD),
        bgcolor=cor,
        padding=ft.padding.symmetric(horizontal=9, vertical=3),
        border_radius=20,
    )


def aviso(texto: str, cor: str = AVISO) -> ft.Container:
    fundo = "#FFF8E1" if cor == AVISO else _tom(cor, "14")
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=cor),
                ft.Text(texto, size=12, color=cor, expand=True),
            ],
            spacing=8,
        ),
        bgcolor=fundo,
        padding=ft.padding.symmetric(horizontal=12, vertical=10),
        border_radius=10,
    )


# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------
def ao_passar(escala: float = 1.02):
    """Devolve o handler de hover que destaca suavemente um cartão ao passar o rato."""
    def _evento(evento) -> None:
        passar = str(getattr(evento, "data", "")).lower() == "true"
        evento.control.scale = escala if passar else 1
        evento.control.update()

    return _evento


def indicador(rotulo: str, valor, icone=None, cor: str = VERDE,
              largura: int | None = 190, col=None, centrado: bool = False,
              tamanho_icone: int = 17, tamanho_valor: int = 26) -> ft.Container:
    """Cartão de indicador. Com `centrado=True` alinha ícone, rótulo e valor ao meio."""
    grelha = {} if col is None else {"col": col}
    lado = tamanho_icone + 13
    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon(icone or ft.Icons.INSIGHTS, size=tamanho_icone,
                                            color=cor),
                            bgcolor=_tom(cor),
                            width=lado,
                            height=lado,
                            border_radius=9,
                            alignment=ft.Alignment(0, 0),
                        ),
                        ft.Text(
                            rotulo.upper(),
                            size=9,
                            color=TEXTO_SUAVE,
                            weight=ft.FontWeight.BOLD,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            expand=not centrado,
                            text_align=ft.TextAlign.CENTER if centrado else None,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=(ft.MainAxisAlignment.CENTER if centrado
                               else ft.MainAxisAlignment.START),
                ),
                ft.Text(str(valor), size=tamanho_valor, weight=ft.FontWeight.BOLD,
                        color=TEXTO,
                        text_align=ft.TextAlign.CENTER if centrado else None),
            ],
            spacing=8,
            tight=True,
            # Centrado: as linhas esticam na largura para o texto ficar no
            # meio exato do cartão (e não encostado ao ícone).
            horizontal_alignment=(ft.CrossAxisAlignment.STRETCH if centrado
                                  else ft.CrossAxisAlignment.START),
        ),
        bgcolor="#FFFFFF",
        padding=14,
        border=ft.border.all(1, CINZA_BORDA),
        border_radius=12,
        shadow=SOMBRA,
        # Realce suave ao passar o rato.
        scale=1,
        animate_scale=ft.Animation(160, ft.AnimationCurve.EASE_OUT),
        on_hover=ao_passar(),
        width=None if col is not None else largura,
        **grelha,
    )


# ---------------------------------------------------------------------------
# Tabelas
# ---------------------------------------------------------------------------
def tabela(cabecalho: list[str], linhas: list[list]) -> ft.Control:
    """Tabela que reparte a largura do cartão pelas colunas (sem scroll)."""
    return tabela_expandida(cabecalho, linhas)


def _unidades_colunas(pesos: list[float], total: int = 12) -> list[int]:
    """Converte pesos em colunas inteiras de uma grelha de 12."""
    soma = sum(pesos) or 1
    exatos = [peso * total / soma for peso in pesos]
    colunas = [max(1, int(valor)) for valor in exatos]

    # As unidades que sobram vão para as colunas com maior parte fracionária,
    # para a grelha fechar sempre nas 12 colunas.
    restos = sorted(range(len(colunas)),
                    key=lambda i: exatos[i] - int(exatos[i]), reverse=True)
    sobra = total - sum(colunas)
    passo = 0
    while sobra > 0:
        colunas[restos[passo % len(restos)]] += 1
        sobra -= 1
        passo += 1
    while sobra < 0:
        maior = max((i for i in range(len(colunas)) if colunas[i] > 1),
                    key=lambda i: colunas[i])
        colunas[maior] -= 1
        sobra += 1
    return colunas


def tabela_expandida(cabecalho: list[str], linhas: list[list],
                     pesos: list[float] | None = None,
                     densa: bool = False) -> ft.Control:
    """Tabela que reparte a largura do cartão pelas colunas (sem scroll).

    Cada linha é uma `ResponsiveRow` de 12 colunas com as mesmas unidades, pelo
    que a tabela ocupa toda a largura do cartão (sem deslocamento horizontal) e
    os valores ficam alinhados com o respetivo cabeçalho.

    Com `densa=True` as linhas ficam mais baixas, para listas longas caberem
    num cartão sem aumentar a altura da página.
    """
    pesos = pesos or [1] * len(cabecalho)
    colunas = _unidades_colunas(pesos)
    espaco_vertical = 6 if densa else 12

    def celula(valor, coluna: int, e_cabecalho: bool = False) -> ft.Control:
        # Nas células de ações (ícones/botões) o controlo é usado tal como vem.
        conteudo = valor if isinstance(valor, ft.Control) else ft.Text(
            str(valor),
            size=11.5 if e_cabecalho else 12,
            weight=ft.FontWeight.BOLD if e_cabecalho else ft.FontWeight.NORMAL,
            color="#FFFFFF" if e_cabecalho else TEXTO,
            no_wrap=True,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        return ft.Container(
            content=conteudo,
            col=coluna,
            padding=ft.padding.symmetric(horizontal=12, vertical=espaco_vertical),
            alignment=ft.Alignment(-1, 0) if not isinstance(valor, ft.Control)
            else ft.Alignment(0, 0),
        )

    def linha(valores, e_cabecalho: bool = False) -> ft.ResponsiveRow:
        return ft.ResponsiveRow(
            [celula(valor, coluna, e_cabecalho)
             for valor, coluna in zip(valores, colunas)],
            spacing=0,
            run_spacing=0,
        )

    if not linhas:
        # Estado vazio tratado em todas as tabelas da aplicação: em vez de uma
        # linha solta, um ícone e uma frase que explicam a ausência de dados.
        corpo = [
            ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.INBOX_OUTLINED, size=18, color="#93A69A"),
                        ft.Text("Sem registos para mostrar.", size=12,
                                color=TEXTO_SUAVE, expand=True),
                    ],
                    spacing=10,
                ),
                padding=ft.padding.symmetric(horizontal=14, vertical=18),
            )
        ]
    else:
        corpo = [
            ft.Container(
                content=linha(celulas),
                border=ft.border.only(bottom=ft.BorderSide(1, CINZA_BORDA)),
            )
            for celulas in linhas
        ]

    return ft.Container(
        content=ft.Column(
            [
                ft.Container(content=linha(cabecalho, True), bgcolor=VERDE_ESCURO),
                *corpo,
            ],
            spacing=0,
            tight=True,
        ),
        border=ft.border.all(1, CINZA_BORDA),
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


# ---------------------------------------------------------------------------
# Formulários
# ---------------------------------------------------------------------------
def campo(rotulo: str, valor: str = "", largura: int = 240, **extra) -> ft.TextField:
    extra.setdefault("filled", True)
    extra.setdefault("fill_color", CINZA_SUAVE)
    extra.setdefault("border_radius", 10)
    extra.setdefault("border_color", CINZA_BORDA)
    extra.setdefault("focused_border_color", VERDE)
    extra.setdefault("content_padding", ft.padding.symmetric(horizontal=12, vertical=14))
    return ft.TextField(label=rotulo, value=str(valor or ""), width=largura, **extra)


def menu_suspenso(rotulo: str, opcoes: list[tuple[str, str]], valor: str | None = None,
                  largura: int | None = 240, ao_mudar=None, **extra) -> ft.Dropdown:
    return ft.Dropdown(
        label=rotulo,
        width=largura,
        value=valor if valor not in (None, "") else None,
        options=[ft.dropdown.Option(key=str(chave), text=str(texto)) for chave, texto in opcoes],
        on_change=ao_mudar,
        filled=True,
        fill_color=CINZA_SUAVE,
        border_radius=10,
        border_color=CINZA_BORDA,
        focused_border_color=VERDE,
        content_padding=ft.padding.symmetric(horizontal=12, vertical=10),
        **extra,
    )


class CampoData:
    """Campo de data (dd/mm/aaaa) com o calendário do Flet à direita.

    O texto pode ser escrito à mão; o botão abre o `ft.DatePicker` e devolve a
    data escolhida já no formato português.
    """

    def __init__(self, page: ft.Page, rotulo: str, valor: str = "",
                 largura: int | None = 240, expandir: int = 0) -> None:
        self.page = page
        inicial = datas.converter_data(str(valor or ""))
        self.campo = campo(
            rotulo,
            inicial.strftime("%d/%m/%Y") if inicial else str(valor or ""),
            largura,
            hint_text="dd/mm/aaaa",
            **({"expand": expandir} if expandir else {}),
        )
        self.botao = ft.IconButton(
            icon=ft.Icons.CALENDAR_MONTH,
            tooltip="Escolher no calendário",
            icon_color=VERDE_TEXTO,
            on_click=self.abrir,
        )
        self.control = ft.Row(
            [self.campo, self.botao],
            spacing=2,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            **({"expand": expandir} if expandir else {}),
        )

    @property
    def value(self) -> str:
        return self.campo.value or ""

    @value.setter
    def value(self, novo: str | None) -> None:
        self.campo.value = str(novo or "")

    def abrir(self, _evento=None) -> None:
        atual = datas.converter_data(self.campo.value)
        seletor = ft.DatePicker(
            first_date=datetime(1970, 1, 1),
            last_date=datetime(2100, 12, 31),
            value=datetime(atual.year, atual.month, atual.day) if atual else None,
            help_text=self.campo.label,
            on_change=self._escolher,
        )
        self.page.open(seletor)

    def _escolher(self, evento) -> None:
        escolhida = evento.control.value
        if not escolhida:
            return
        if isinstance(escolhida, date):
            self.campo.value = escolhida.strftime("%d/%m/%Y")
        else:
            self.campo.value = datas.formatar_data(str(escolhida))
        self.page.update()


def campo_data(page: ft.Page, rotulo: str, valor: str = "",
               largura: int | None = 240, expandir: int = 0) -> CampoData:
    return CampoData(page, rotulo, valor, largura, expandir)


def _estilo_botao(cor: str, preenchido: bool) -> ft.ButtonStyle:
    return ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=10),
        padding=ft.padding.symmetric(horizontal=16, vertical=12),
        elevation=0 if preenchido else 0,
        color="#FFFFFF" if preenchido else VERDE_TEXTO,
        bgcolor=cor if preenchido else None,
        overlay_color=_tom(cor, "1F"),
        side=None if preenchido else ft.BorderSide(1, CINZA_BORDA),
    )


def botao(texto: str, ao_clicar, principal: bool = True, icone=None) -> ft.Control:
    if principal:
        return ft.ElevatedButton(
            texto,
            on_click=ao_clicar,
            icon=icone,
            height=42,
            bgcolor=VERDE,
            color="#FFFFFF",
            style=_estilo_botao(VERDE, True),
        )
    return ft.OutlinedButton(
        texto,
        on_click=ao_clicar,
        icon=icone,
        height=42,
        style=_estilo_botao(VERDE, False),
    )


def linha_info(rotulo: str, valor: str) -> ft.Row:
    return ft.Row(
        [
            ft.Text(rotulo, size=12, color=TEXTO_SUAVE, width=200),
            ft.Text(str(valor), size=12, color=TEXTO, weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.RIGHT, expand=True),
        ],
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


# ---------------------------------------------------------------------------
# Mensagens
# ---------------------------------------------------------------------------
def mensagem(page: ft.Page, texto: str, erro: bool = False) -> None:
    try:
        page.open(
            ft.SnackBar(
                content=ft.Row(
                    [
                        ft.Icon(
                            ft.Icons.ERROR_OUTLINE if erro else ft.Icons.CHECK_CIRCLE_OUTLINE,
                            size=16,
                            color="#FFFFFF",
                        ),
                        ft.Text(texto, color="#FFFFFF", size=12, expand=True),
                    ],
                    spacing=8,
                ),
                bgcolor=ERRO if erro else VERDE_ESCURO,
                behavior=ft.SnackBarBehavior.FLOATING,
                margin=ft.margin.all(24),
                shape=ft.RoundedRectangleBorder(radius=10),
            )
        )
    except Exception:
        page.update()
