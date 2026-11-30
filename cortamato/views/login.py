"""Ecrã de autenticação: cartão de vidro sobre a fotografia da prova."""

from __future__ import annotations

import threading

import flet as ft

from ..controllers.base import ErroValidacao
from . import common

#: Largura do formulário.
LARGURA_FORMULARIO = 400

#: Texto claro sobre a fotografia.
TEXTO_CLARO = "#FFFFFF"
TEXTO_SUAVE_CLARO = "#C6DFD1"

#: Vidro: preenchimentos e traços translúcidos.
VIDRO = "#1FFFFFFF"
VIDRO_BORDA = "#38FFFFFF"
VIDRO_INTERNO = "#14FFFFFF"


def _rotulo(texto: str) -> ft.Text:
    """Rótulo acima do campo."""
    return ft.Text(
        texto,
        size=10.5,
        weight=ft.FontWeight.W_600,
        color=TEXTO_SUAVE_CLARO,
    )


def _bloco(rotulo: str, campo: ft.TextField) -> ft.Control:
    """Rótulo + campo, com pouco espaço entre os dois."""
    return ft.Column(
        [_rotulo(rotulo), campo],
        spacing=5,
        tight=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


def _campo(icone, dica: str, password: bool = False) -> ft.TextField:
    """Campo de vidro: preenchimento e contorno translúcidos, texto branco.

    Sem `label` flutuante: com a altura certa para caber na moldura, o rótulo
    ficava cortado pelo contorno. O nome do campo vai numa linha por cima.
    """
    return ft.TextField(
        hint_text=dica,
        password=password,
        can_reveal_password=password,
        prefix_icon=icone,
        text_size=13,
        height=46,
        color=TEXTO_CLARO,
        cursor_color=TEXTO_CLARO,
        filled=True,
        fill_color=VIDRO,
        border_color=VIDRO_BORDA,
        focused_border_color="#8FE0B2",
        focused_border_width=1.4,
        border_radius=12,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=8),
        hint_style=ft.TextStyle(size=12.5, color="#A9C9B7"),
    )


def _emblema(altura: int = 62) -> ft.Control:
    """Só o emblema do logótipo.

    A legenda "Desporto Escolar" é verde e desapareceria sobre a fotografia
    escura; a versão recortada é gerada em `cortamato/utils/logo.py`.
    """
    ficheiro = common.EMBLEMA
    if not (common.PASTA_ASSETS / ficheiro).is_file():
        ficheiro = common.LOGO
    return ft.Image(
        src=ficheiro,
        height=altura,
        fit=ft.ImageFit.CONTAIN,
        semantics_label="Desporto Escolar",
    )


def construir(app) -> ft.Control:
    campo_utilizador = _campo(ft.Icons.PERSON_OUTLINE, "O seu nome de utilizador")
    campo_utilizador.autofocus = True
    campo_password = _campo(ft.Icons.LOCK_OUTLINE, "A sua palavra-passe", password=True)

    estado = ft.Text("", size=12, color=common.ERRO, expand=True)
    aviso_erro = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.ERROR_OUTLINE, size=15, color="#FFB4AB"),
                estado,
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor="#4DF4433A",
        border=ft.border.all(1, "#66FF8A80"),
        border_radius=10,
        padding=ft.padding.symmetric(horizontal=12, vertical=10),
        visible=False,
    )

    def entrar(_evento=None):
        aviso_erro.visible = False
        try:
            app.auth.autenticar(campo_utilizador.value or "", campo_password.value or "")
        except ErroValidacao as erro:
            estado.value = str(erro)
            aviso_erro.visible = True
            app.page.update()
            return
        app.mostrar_aplicacao("inicio")

    def limpar_erro(_evento=None):
        if aviso_erro.visible:
            aviso_erro.visible = False
            estado.value = ""
            app.page.update()

    campo_utilizador.on_change = limpar_erro
    campo_password.on_change = limpar_erro
    campo_password.on_submit = entrar

    # Em ecrãs estreitos o formulário encolhe para caber no telemóvel.
    largura_ecra = getattr(app.page, "width", None)
    largura = LARGURA_FORMULARIO
    if largura_ecra:
        largura = max(240, min(LARGURA_FORMULARIO, int(largura_ecra) - 64))

    formulario = ft.Container(
        content=ft.Column(
            [
                # Emblema numa pastilha redonda e translúcida.
                ft.Row(
                    [
                        ft.Container(
                            content=_emblema(),
                            width=84,
                            height=84,
                            border_radius=42,
                            bgcolor=VIDRO_INTERNO,
                            border=ft.border.all(1, "#2BFFFFFF"),
                            alignment=ft.Alignment(0, 0),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    tight=True,
                ),
                ft.Text(
                    "Corta-Mato Escolar",
                    size=25,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO_CLARO,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Row(
                    [
                        ft.Container(width=40, height=3, bgcolor=common.VERMELHO,
                                     border_radius=2),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    tight=True,
                ),
                ft.Container(height=1, bgcolor="#26FFFFFF"),
                ft.Text(
                    "Iniciar sessão",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO_CLARO,
                ),
                _bloco("Utilizador", campo_utilizador),
                _bloco("Palavra-passe", campo_password),
                aviso_erro,
                ft.ElevatedButton(
                    "Entrar",
                    icon=ft.Icons.LOGIN,
                    on_click=entrar,
                    width=largura - 56,
                    height=48,
                    bgcolor=common.VERDE,
                    color="#FFFFFF",
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=12),
                        elevation=0,
                        overlay_color="#26FFFFFF",
                        text_style=ft.TextStyle(size=13, weight=ft.FontWeight.BOLD),
                    ),
                ),
                ft.Text(
                    "Problemas a entrar? Contacte o administrador do sistema.",
                    size=9.5,
                    color="#8FB7A0",
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        width=largura,
        padding=ft.padding.symmetric(horizontal=28, vertical=28),
        bgcolor="#1CFFFFFF",
        border=ft.border.all(1, VIDRO_BORDA),
        border_radius=24,
        shadow=ft.BoxShadow(
            blur_radius=40,
            spread_radius=2,
            color="#59001A10",
            offset=ft.Offset(0, 18),
        ),
        # Entrada suave: sobe e aparece ao abrir o ecrã.
        opacity=0,
        offset=ft.Offset(0, 0.05),
        animate_opacity=ft.Animation(480, ft.AnimationCurve.EASE_OUT),
        animate_offset=ft.Animation(480, ft.AnimationCurve.EASE_OUT),
    )

    def _entrada():
        try:
            formulario.opacity = 1
            formulario.offset = ft.Offset(0, 0)
            app.page.update()
        except Exception:  # noqa: BLE001 - a animação nunca deve bloquear o login
            pass

    threading.Timer(0.15, _entrada).start()

    conteudo = ft.Container(
        content=ft.Column(
            [formulario],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        ),
        expand=True,
        padding=24,
    )

    # ------------------------------------------------------------------
    # Fundo fotográfico com camada de escurecimento
    # ------------------------------------------------------------------
    imagem = common.imagem_fundo()
    camadas: list[ft.Control] = [
        ft.Container(
            expand=True,
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1, -1),
                end=ft.Alignment(1, 1),
                colors=[common.VERDE_ESCURO, common.VERDE_PROFUNDO],
            ),
        )
    ]
    if imagem:
        camadas.append(
            ft.Container(
                expand=True,
                bgcolor=common.VERDE_PROFUNDO,
                image=common.fundo(imagem, 0.34),
            )
        )
    camadas.append(
        ft.Container(
            expand=True,
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1, -1),
                end=ft.Alignment(1, 1),
                colors=["#5C033A23", "#E8033A23"],
            ),
        )
    )
    camadas.append(ft.Container(content=conteudo, expand=True))

    return ft.Stack(camadas, expand=True, fit=ft.StackFit.EXPAND)
