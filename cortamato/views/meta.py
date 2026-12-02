"""Vista do secretariado de meta: chegadas, desistências e desclassificações."""

from __future__ import annotations

import re

import flet as ft

from ..controllers.base import ErroValidacao, PermissaoNegada
from . import common

#: A base de dados devolve a hora como texto `aaaa-mm-dd hh:mm:ss`.
_PADRAO_HORA = re.compile(r"(\d{1,2}):(\d{2})(?::(\d{2}(?:\.\d+)?))?")


def _minutos(hora) -> float | None:
    """Converte a hora da chegada em minutos desde a meia-noite."""
    if hora is None:
        return None
    horas = getattr(hora, "hour", None)
    mins = getattr(hora, "minute", None)
    if horas is not None and mins is not None:
        segs = getattr(hora, "second", 0) or 0
        return int(horas) * 60 + int(mins) + float(segs) / 60
    encontrado = _PADRAO_HORA.search(str(hora))
    if not encontrado:
        return None
    segs = float(encontrado.group(3) or 0)
    return int(encontrado.group(1)) * 60 + int(encontrado.group(2)) + segs / 60


def _hora_curta(hora) -> str:
    """Devolve só a hora (`hh:mm`) de um instante completo."""
    if hora is None:
        return "—"
    encontrado = _PADRAO_HORA.search(str(hora))
    if not encontrado:
        return str(hora)
    return f"{int(encontrado.group(1)):02d}:{encontrado.group(2)}"


def construir(app) -> ft.Control:
    page = app.page
    controlador = app.meta
    resumo = controlador.resumo()
    ultima = controlador.ultima_chegada()

    # ------------------------------------------------------------------
    # Registo de chegadas
    # ------------------------------------------------------------------
    campo_dorsal = ft.TextField(
        label="Dorsal à chegada", width=220, autofocus=True, hint_text="Ex.: 42"
    )
    campo_cartao = common.campo("Leitura do QRCode do cartão (alternativo)", "", 300)

    def registar_por_dorsal(_evento=None):
        try:
            resultado = controlador.registar_por_dorsal(campo_dorsal.value or "", "qr")
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(
            page,
            f"{resultado['ordem']}º — dorsal {resultado['dorsal']} · {resultado['aluno']} "
            f"({resultado['turma']})",
        )
        app.navegar("meta")

    campo_dorsal.on_submit = registar_por_dorsal

    def registar_por_cartao(_evento):
        try:
            resultado = controlador.registar_por_cartao(campo_cartao.value or "", "qr")
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(
            page, f"{resultado['ordem']}º — {resultado['aluno']} ({resultado['turma']})"
        )
        app.navegar("meta")

    def desfazer(_evento):
        removido = controlador.desfazer_ultima()
        if removido is None:
            common.mensagem(page, "Não existem chegadas para remover.", erro=True)
            return
        common.mensagem(page, "Última chegada removida e ordem renumerada.")
        app.navegar("meta")

    estado_ultima = (
        f"{ultima['ordem']}º — dorsal {ultima['dorsal']} · {ultima['aluno']} "
        f"({ultima['turma'] or '—'}) às {_hora_curta(ultima['hora'])}"
        if ultima else "Ainda não foram registadas chegadas."
    )

    indicadores = ft.ResponsiveRow(
        [
            common.indicador("Próxima ordem", resumo["ordem_seguinte"], ft.Icons.TIMER,
                             col={"xs": 6, "sm": 4, "md": 2}),
            common.indicador("Chegadas", resumo["chegadas"], ft.Icons.FLAG,
                             col={"xs": 6, "sm": 4, "md": 2}),
            common.indicador("Participantes", resumo["participantes"],
                             ft.Icons.DIRECTIONS_RUN, col={"xs": 6, "sm": 4, "md": 2}),
            common.indicador("Desistências", resumo["desistentes"], ft.Icons.PERSON_OFF,
                             col={"xs": 6, "sm": 4, "md": 2}),
            common.indicador("Desclassificados", resumo["desclassificados"],
                             ft.Icons.BLOCK, col={"xs": 6, "sm": 4, "md": 2}),
        ],
        spacing=12,
        run_spacing=12,
    )

    bloco_registo = common.cartao(
        ft.Text("Registo de chegadas", size=15, weight=ft.FontWeight.BOLD),
        common.subtitulo(
            "O registo é feito pela leitura do dorsal no funil de meta. "
            "A ordem de chegada é atribuída automaticamente."
        ),
        ft.Row([
            campo_dorsal,
            common.botao("Registar chegada", registar_por_dorsal, icone=ft.Icons.PLAY_ARROW),
            common.botao("Desfazer última", desfazer, principal=False, icone=ft.Icons.UNDO),
        ], wrap=True, spacing=12),
        ft.Row([campo_cartao,
                common.botao("Registar por cartão", registar_por_cartao, principal=False,
                             icone=ft.Icons.QR_CODE)], wrap=True, spacing=12),
        common.aviso(f"Última chegada: {estado_ultima}"),
    )

    # ------------------------------------------------------------------
    # Tabela de chegadas com correção
    # ------------------------------------------------------------------
    def abrir_correcao(chegada_id: int, ordem_atual: int):
        campo_posicao = ft.TextField(label="Nova posição", value=str(ordem_atual), width=160)
        dialogo = ft.AlertDialog(
            title=ft.Text("Corrigir ordem de chegada"),
            content=ft.Column([
                ft.Text("A lista é renumerada automaticamente após a correção.", size=12),
                campo_posicao,
            ], spacing=10, tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _e: page.close(dialogo)),
                ft.ElevatedButton("Guardar", on_click=lambda _e: confirmar_correcao()),
            ],
        )

        def confirmar_correcao():
            try:
                controlador.mover_chegada(chegada_id, campo_posicao.value or "")
            except (ErroValidacao, PermissaoNegada) as erro:
                page.close(dialogo)
                common.mensagem(page, str(erro), erro=True)
                return
            page.close(dialogo)
            common.mensagem(page, "Ordem de chegada corrigida.")
            app.navegar("meta")

        page.open(dialogo)

    chegadas = controlador.listar_chegadas(100)
    if chegadas:
        linhas = []
        for item in chegadas:
            linhas.append([
                ft.Text(str(item["ordem"]), size=12, weight=ft.FontWeight.BOLD),
                str(item["dorsal"]),
                item["aluno"],
                item["turma"] or "—",
                item["escalao"] or "—",
                _hora_curta(item["hora"]),
                "QRCode" if item["metodo"] == "qr" else "Manual",
                ft.IconButton(
                    icon=ft.Icons.EDIT,
                    tooltip="Corrigir ordem",
                    icon_size=16,
                    on_click=lambda _e, cid=item["chegada_id"], pos=item["ordem"]:
                        abrir_correcao(cid, pos),
                ),
            ])
        tabela_chegadas: ft.Control = common.tabela_expandida(
            ["Ord.", "Dorsal", "Nome", "Turma", "Escalão", "Hora", "Método", ""],
            linhas,
            pesos=[0.8, 1, 3, 1.2, 1.6, 1.2, 1.2, 0.8],
            densa=True,
        )
    else:
        tabela_chegadas = common.aviso("Sem chegadas registadas.")

    # ------------------------------------------------------------------
    # Ocorrências
    # ------------------------------------------------------------------
    lista_participantes = app.partida.listar_participantes()
    seletor_participante = common.menu_suspenso(
        "Participante",
        [(item["participacao_id"],
          f"{item['dorsal']} — {item['aluno']} ({item['turma'] or 'sem turma'})")
         for item in lista_participantes],
        largura=420,
    )
    campo_motivo = common.campo("Motivo", "", 320)

    def desistir(_evento):
        try:
            controlador.registar_desistencia(
                int(seletor_participante.value) if seletor_participante.value else 0,
                campo_motivo.value or "",
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Desistência registada.")
        app.navegar("meta")

    def desclassificar(_evento):
        try:
            controlador.registar_desclassificacao(
                int(seletor_participante.value) if seletor_participante.value else 0,
                campo_motivo.value or "",
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Desclassificação registada.")
        app.navegar("meta")

    def repor(_evento):
        try:
            controlador.repor_participante(
                int(seletor_participante.value) if seletor_participante.value else 0
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Participante reposto como classificado.")
        app.navegar("meta")

    ocorrencias = controlador.listar_ocorrencias()
    bloco_ocorrencias = common.cartao(
        ft.Text("Desistências, desclassificações e correções", size=15,
                weight=ft.FontWeight.BOLD),
        ft.Row([seletor_participante], wrap=True),
        ft.Row([campo_motivo,
                common.botao("Desistência", desistir, principal=False,
                             icone=ft.Icons.PERSON_OFF),
                common.botao("Desclassificação", desclassificar, principal=False,
                             icone=ft.Icons.BLOCK)], wrap=True, spacing=12),
        ft.Row([common.botao("Repor participante", repor, principal=False,
                             icone=ft.Icons.RESTORE)]),
        common.separador(),
        common.painel(
            common.tabela(
                ["Tipo", "Dorsal", "Nome", "Turma", "Motivo", "Hora"],
                [[item["tipo"].capitalize(), item["dorsal"], item["aluno"],
                  item["turma"] or "—", item["motivo"] or "—",
                  _hora_curta(item["hora"])]
                 for item in ocorrencias],
            ) if ocorrencias else common.aviso("Sem ocorrências registadas.")
        ) if not app.mov else (
            common.tabela(
                ["Tipo", "Dorsal", "Nome", "Turma", "Motivo", "Hora"],
                [[item["tipo"].capitalize(), item["dorsal"], item["aluno"],
                  item["turma"] or "—", item["motivo"] or "—",
                  _hora_curta(item["hora"])]
                 for item in ocorrencias],
            ) if ocorrencias else common.aviso("Sem ocorrências registadas.")
        ),
        expandir=not app.mov,
    )

    # ------------------------------------------------------------------
    # Gráfico de evolução das chegadas (linha acumulada)
    # ------------------------------------------------------------------
    def rotulo_hora(minutos_totais: float) -> str:
        total = int(round(minutos_totais)) % (24 * 60)
        return f"{total // 60:02d}:{total % 60:02d}"

    marcados: list[tuple[float, int]] = []
    for item in chegadas:
        momento = _minutos(item.get("hora"))
        if momento is not None:
            marcados.append((momento, int(item["ordem"])))
    # Ordena pela ordem de chegada (e não pelo relógio), para a linha seguir
    # a sequência real mesmo quando a prova passa da meia-noite.
    marcados.sort(key=lambda registo: registo[1])

    if marcados:
        # A prova pode atravessar a meia-noite: se uma chegada for anterior à
        # anterior, considera-se que já pertence ao dia seguinte.
        deslocados: list[tuple[float, int]] = []
        anterior: float | None = None
        for momento, ordem in marcados:
            while anterior is not None and momento < anterior - 12 * 60:
                momento += 24 * 60
            deslocados.append((momento, ordem))
            anterior = momento

        inicio = deslocados[0][0]
        pontos = [
            ft.LineChartDataPoint(
                x=round(momento - inicio, 1),
                y=ordem,
                tooltip=f"{ordem}º · {rotulo_hora(momento)}",
            )
            for momento, ordem in deslocados
        ]
        duracao = max(ponto.x for ponto in pontos)
        topo = max(ordem for _momento, ordem in deslocados)
        # A linha é esticada à largura do cartão (um `LineChart` sem largura
        # ficaria com zero pixéis dentro da coluna do cartão).
        grafico: ft.Control = ft.Row(
            [
                ft.LineChart(
                    data_series=[
                        ft.LineChartData(
                            data_points=pontos,
                            stroke_width=3,
                            color=common.VERDE,
                            curved=len(pontos) > 2,
                            stroke_cap_round=True,
                            point=True,
                            below_line_bgcolor="#E8F2EA",
                        )
                    ],
                    min_x=0,
                    max_x=max(duracao, 1),
                    min_y=0,
                    max_y=max(topo + 1, 2),
                    bottom_axis=ft.ChartAxis(
                        labels=[
                            ft.ChartAxisLabel(
                                value=momento,
                                label=ft.Container(
                                    content=ft.Text(rotulo_hora(inicio + momento), size=9,
                                                    color=common.TEXTO_SUAVE),
                                    padding=ft.padding.only(top=6),
                                ),
                            )
                            for momento in sorted(
                                {0.0, round(duracao / 2, 1), round(duracao, 1)}
                            )
                        ],
                        labels_size=26,
                    ),
                    left_axis=ft.ChartAxis(
                        labels=[
                            ft.ChartAxisLabel(
                                value=valor,
                                label=ft.Text(str(int(valor)), size=9,
                                              color=common.TEXTO_SUAVE),
                            )
                            for valor in sorted({1, topo})
                        ],
                        labels_size=26,
                    ),
                    horizontal_grid_lines=ft.ChartGridLines(
                        color=common.CINZA_BORDA, width=1, dash_pattern=[3, 3]
                    ),
                    height=170,
                    expand=True,
                )
            ],
            spacing=0,
        )
        nota_final = common.subtitulo(
            f"{topo} chegadas em {int(round(duracao))} min "
            f"(das {rotulo_hora(inicio)} às {rotulo_hora(inicio + duracao)})."
        )
    else:
        grafico = common.vazio(
            "A evolução das chegadas aparece aqui assim que forem registadas."
            if not chegadas else
            "Não foi possível ler a hora das chegadas registadas."
        )
        nota_final = common.subtitulo(
            "Cada ponto da linha corresponde a uma chegada registada no funil de meta."
        )

    cartao_grafico = common.cartao(
        common.titulo_seccao("Evolução das chegadas", ft.Icons.SHOW_CHART),
        common.subtitulo("Chegadas acumuladas ao longo do tempo, na ordem registada."),
        grafico,
        nota_final,
        expandir=not app.mov,
    )

    cartao_chegadas = common.cartao(
        ft.Text(f"Chegadas registadas ({len(chegadas)})", size=15,
                weight=ft.FontWeight.BOLD),
        common.painel(tabela_chegadas) if not app.mov else tabela_chegadas,
        expandir=not app.mov,
    )

    titulo = common.titulo("Secretariado de meta")
    if app.mov:
        return common.pagina(
            titulo, indicadores, bloco_registo, cartao_grafico, cartao_chegadas,
            bloco_ocorrencias, mov=True, espacamento=14,
        )

    # Registo e gráfico à esquerda; as duas listas (chegadas e ocorrências)
    # repartem a altura da direita e rolam dentro do respetivo cartão.
    cartao_chegadas.expand = 2
    bloco_ocorrencias.expand = 3
    coluna_esquerda = ft.Column([bloco_registo, cartao_grafico], expand=2, spacing=12)
    coluna_direita = ft.Column([cartao_chegadas, bloco_ocorrencias], expand=3, spacing=12)
    return common.pagina(
        titulo,
        indicadores,
        ft.Row(
            [coluna_esquerda, coluna_direita],
            expand=True,
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        espacamento=14,
    )
