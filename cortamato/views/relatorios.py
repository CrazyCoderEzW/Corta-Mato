"""Vista de relatórios, exportações e comunicação aos diretores de turma."""

from __future__ import annotations

import flet as ft

from ..controllers.base import ErroValidacao, PermissaoNegada
from . import common


def construir(app) -> ft.Control:
    page = app.page
    controlador = app.relatorios

    area_preview = ft.Column(
        [common.aviso("Escolha um relatório para pré-visualizar os dados.")],
        spacing=8,
    )

    def previsualizar(chave: str):
        try:
            relatorio = controlador.obter(chave)
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        except Exception as erro:  # noqa: BLE001
            common.mensagem(page, f"Erro ao gerar o relatório: {erro}", erro=True)
            return

        controlos: list[ft.Control] = [
            ft.Text(relatorio["titulo"], size=15, weight=ft.FontWeight.BOLD),
            common.subtitulo(relatorio["subtitulo"]),
        ]
        for linha in relatorio["resumo"]:
            controlos.append(ft.Text(linha, size=11, color=common.TEXTO_SUAVE))
        controlos.append(
            common.tabela_expandida(
                relatorio["cabecalho"],
                relatorio["registos"],
                pesos=relatorio["larguras"],
            )
            if relatorio["registos"]
            else common.aviso("Este relatório não tem registos para apresentar.")
        )
        area_preview.controls = controlos
        page.update()

    def exportar(chave: str, formato: str):
        try:
            destino = controlador.exportar(chave, formato)
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, f"Ficheiro gerado: {destino}")

    # Um relatório por linha (título + ações em ícones): a lista dos oito
    # relatórios cabe na coluna sem empurrar a página para baixo.
    linhas_relatorios: list[ft.Control] = []
    for chave, titulo in controlador.definicoes():
        linhas_relatorios.append(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Text(titulo, size=12, expand=True, max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS),
                        ft.IconButton(ft.Icons.VISIBILITY, tooltip="Pré-visualizar",
                                      icon_size=17,
                                      on_click=lambda _e, c=chave: previsualizar(c)),
                        ft.IconButton(ft.Icons.PICTURE_AS_PDF, tooltip="Exportar PDF",
                                      icon_size=17, icon_color=common.VERMELHO,
                                      on_click=lambda _e, c=chave: exportar(c, "pdf")),
                        ft.IconButton(ft.Icons.TABLE_CHART, tooltip="Exportar CSV",
                                      icon_size=17, icon_color=common.VERDE_TEXTO,
                                      on_click=lambda _e, c=chave: exportar(c, "csv")),
                    ],
                    spacing=2,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.padding.symmetric(horizontal=8, vertical=4),
                border=ft.border.only(bottom=ft.BorderSide(1, common.CINZA_BORDA)),
            )
        )

    cartao_relatorios = common.cartao(
        ft.Text("Relatórios disponíveis", size=15, weight=ft.FontWeight.BOLD),
        ft.Column(linhas_relatorios, spacing=0),
    )

    # ------------------------------------------------------------------
    # Comunicação aos diretores de turma
    # ------------------------------------------------------------------
    area_mensagem = common.campo(
        "Mensagem a enviar aos diretores de turma", "", 900,
        multiline=True, min_lines=6, max_lines=8,
    )

    def ver_mensagem(_evento):
        try:
            dados = controlador.comunicacao_dt()
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        area_mensagem.value = dados["corpo"]
        common.mensagem(
            page,
            f"Mensagem preparada para {len(dados['por_turma'])} turma(s) e "
            f"{len(dados['destinatarios'])} destinatário(s).",
        )
        page.update()

    def guardar_mensagem(_evento):
        try:
            texto, eml = controlador.exportar_comunicacao()
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, f"Mensagem guardada em {texto} e {eml}")

    bloco_comunicacao = common.cartao(
        ft.Text("Comunicação aos diretores de turma", size=15, weight=ft.FontWeight.BOLD),
        common.subtitulo(
            "A mensagem agrupa os alunos por turma, distinguindo participantes e elementos de "
            "apoio à organização, e destina-se à justificação de faltas."
        ),
        ft.Row([
            common.botao("Gerar mensagem", ver_mensagem, icone=ft.Icons.EMAIL),
            common.botao("Guardar (.txt /.eml)", guardar_mensagem, principal=False,
                         icone=ft.Icons.SAVE),
        ], wrap=True, spacing=10),
        area_mensagem,
    )

    bloco_exportacoes = common.cartao(
        ft.Text("Pasta de exportações", size=15, weight=ft.FontWeight.BOLD),
        common.subtitulo(
            "Os ficheiros são guardados em «exportacoes» (PDF/CSV) e em «comunicacoes» "
            "(mensagens .txt/.eml), dentro da pasta do projeto."
        ),
    )

    cartao_preview = common.cartao(
        ft.Text("Pré-visualização", size=15, weight=ft.FontWeight.BOLD),
        common.painel(area_preview) if not app.mov else area_preview,
        expandir=not app.mov,
    )

    titulo = common.titulo("Relatórios e exportações")
    if app.mov:
        return common.pagina(
            titulo, bloco_exportacoes, cartao_relatorios, cartao_preview,
            bloco_comunicacao, mov=True, espacamento=14,
        )

    # Exportações e lista de relatórios à esquerda; pré-visualização e
    # comunicação à direita. A pré-visualização ocupa a altura livre.
    area_preview.expand = True
    area_preview.scroll = ft.ScrollMode.AUTO
    coluna_esquerda = ft.Column(
        [bloco_exportacoes, cartao_relatorios],
        expand=2,
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
    )
    coluna_direita = ft.Column(
        [cartao_preview, bloco_comunicacao],
        expand=3,
        spacing=12,
    )
    return common.pagina(
        titulo,
        ft.Row(
            [coluna_esquerda, coluna_direita],
            expand=True,
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        espacamento=14,
    )
