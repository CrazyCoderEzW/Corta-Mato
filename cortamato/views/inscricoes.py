"""Vista do secretariado de inscrições."""

from __future__ import annotations

import flet as ft

from ..controllers.base import P_INSCRICOES, ErroValidacao, PermissaoNegada
from ..models.repos_inscricoes import ETIQUETAS_ESTADO
from ..utils import datas
from . import common


def construir(app) -> ft.Control:
    page = app.page
    controlador = app.inscricoes
    pode_gerir = app.sessao.tem(P_INSCRICOES)

    # ------------------------------------------------------------------
    # Filtros e tabela
    # ------------------------------------------------------------------
    pesquisa = common.campo("Pesquisar (nome, nº, turma)", "", 260)
    filtro_estado = common.menu_suspenso(
        "Estado", [("", "Todos")] + [(codigo, rotulo) for codigo, rotulo in controlador.estados()],
        largura=200,
    )
    filtro_escalao = common.menu_suspenso(
        "Escalão",
        [("", "Todos")] + [(item["id"], f"{item['designacao']} ({item['sexo']})")
                           for item in app.configuracoes.listar_escaloes()],
        largura=220,
    )
    area_tabela = ft.Column([], spacing=8)
    area_resumo = ft.ResponsiveRow([], spacing=12, run_spacing=12)

    def carregar_tabela(_evento=None):
        escalao_id = int(filtro_escalao.value) if filtro_escalao.value else None
        linhas = controlador.listar(
            pesquisa.value or "", filtro_estado.value or "", escalao_id
        )
        if linhas:
            area_tabela.controls = [
                common.tabela_expandida(
                    ["Nº", "Nome", "Sexo", "Nasc.", "Turma", "Escalão", "Estado",
                     "Inscrição", "Dorsal", "Chegada"],
                    [[linha["numero"] or "—", linha["aluno"], linha["sexo"],
                      datas.formatar_data(linha["data_nascimento"]),
                      linha["turma"] or "—", linha["escalao"] or "—",
                      ETIQUETAS_ESTADO.get(linha["estado"], linha["estado"]),
                      datas.formatar_data(linha["data_inscricao"]),
                      linha["dorsal"] or "—", linha["chegada_ordem"] or "—"]
                     for linha in linhas],
                    pesos=[0.8, 3, 0.8, 1.4, 1.1, 2, 1.8, 1.4, 1, 1],
                    densa=True,
                )
            ]
        else:
            area_tabela.controls = [common.aviso("Não existem inscrições para os filtros indicados.")]
        page.update()

    resumo = controlador.resumo()
    area_resumo.controls = [
        common.indicador("Total", resumo["total"], ft.Icons.EDIT_NOTE,
                         col={"xs": 6, "sm": 3}),
        common.indicador("Inscritos", resumo["inscritos"], ft.Icons.PERSON_ADD,
                         col={"xs": 6, "sm": 3}),
        common.indicador("Participantes", resumo["participantes"],
                         ft.Icons.DIRECTIONS_RUN, col={"xs": 6, "sm": 3}),
        common.indicador("Organização", resumo["organizacao"], ft.Icons.GROUPS,
                         col={"xs": 6, "sm": 3}),
    ]

    # ------------------------------------------------------------------
    # Nova inscrição
    # ------------------------------------------------------------------
    alunos_disponiveis = controlador.alunos_sem_inscricao()
    opcoes_alunos = [
        (aluno["id"], f"{aluno['nome']} — {aluno['numero'] or 's/n'} ({aluno['turma'] or 'sem turma'})")
        for aluno in alunos_disponiveis
    ]
    aluno_sel = common.menu_suspenso("Aluno", opcoes_alunos, largura=None, expand=1)
    estado_novo = common.menu_suspenso(
        "Estado da inscrição",
        [("inscrito", "Inscrito"), ("organizacao", "Organização (apoio)")],
        valor="inscrito", largura=None, expand=1,
    )

    def registar(_evento):
        try:
            controlador.criar(
                int(aluno_sel.value) if aluno_sel.value else 0,
                estado_novo.value or "inscrito",
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Inscrição registada com sucesso.")
        app.navegar("inscricoes")

    seccao_nova = ft.Column(
        [
            ft.Text("Nova inscrição", size=13, weight=ft.FontWeight.BOLD),
            ft.Text(
                "O escalão é determinado automaticamente a partir do sexo, da "
                "data de nascimento e do ano de referência definido nas "
                "configurações.",
                size=11,
                color=common.TEXTO_SUAVE,
            ),
            ft.Row([aluno_sel], spacing=0),
            ft.Row([estado_novo], spacing=0),
            ft.Row([common.botao("Registar inscrição", registar,
                                 icone=ft.Icons.ADD)]),
        ],
        spacing=8,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    # ------------------------------------------------------------------
    # Inscrever aluno novo (registo manual)
    # ------------------------------------------------------------------
    manual_numero = common.campo("Nº do aluno", "", None, expand=1)
    manual_nome = common.campo("Nome completo", "", None, expand=2)
    manual_sexo = common.menu_suspenso(
        "Sexo", [("M", "Masculino"), ("F", "Feminino")], largura=None, expand=1
    )
    manual_nascimento = common.campo_data(
        page, "Data de nascimento", largura=None, expandir=3
    )
    manual_turma = common.campo("Turma", "", None, expand=1, hint_text="ex.: 10A")

    def inscrever_manual(_evento):
        try:
            controlador.inscrever_novo_aluno(
                manual_numero.value or "",
                manual_nome.value or "",
                manual_sexo.value or "",
                manual_nascimento.value or "",
                manual_turma.value or "",
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Aluno registado e inscrição criada.")
        app.navegar("inscricoes")

    seccao_manual = ft.Column(
        [
            ft.Text("Inscrever aluno novo", size=13, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Escreva os dados do aluno: fica inscrito como «Inscrito», com "
                "o escalão calculado automaticamente. Se a turma ainda não "
                "existir, é criada.",
                size=11,
                color=common.TEXTO_SUAVE,
            ),
            ft.Row([manual_numero, manual_nome, manual_sexo], spacing=10),
            ft.Row([manual_nascimento.control, manual_turma], spacing=10,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Row([common.botao("Registar aluno e inscrever", inscrever_manual,
                                 icone=ft.Icons.PERSON_ADD)]),
        ],
        spacing=8,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    # ------------------------------------------------------------------
    # Alterar / anular
    # ------------------------------------------------------------------
    todas = controlador.listar()
    seletor_inscricao = common.menu_suspenso(
        "Inscrição a alterar",
        [(linha["id"], f"#{linha['id']} — {linha['aluno']} ({linha['turma'] or 'sem turma'})")
         for linha in todas],
        largura=None,
        expand=1,
    )
    estado_alterar = common.menu_suspenso(
        "Novo estado",
        [(codigo, rotulo) for codigo, rotulo in controlador.estados()],
        largura=None,
        expand=1,
    )

    def preencher(_evento=None):
        escolhida = next((linha for linha in todas if str(linha["id"]) == str(seletor_inscricao.value)), None)
        if escolhida:
            estado_alterar.value = escolhida["estado"]
            page.update()

    seletor_inscricao.on_change = preencher

    def guardar_alteracao(_evento):
        try:
            controlador.atualizar(
                int(seletor_inscricao.value) if seletor_inscricao.value else 0,
                estado_alterar.value or "",
            )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Inscrição atualizada.")
        app.navegar("inscricoes")

    def anular(_evento):
        if not seletor_inscricao.value:
            common.mensagem(page, "Selecione a inscrição a anular.", erro=True)
            return
        try:
            controlador.anular(int(seletor_inscricao.value))
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Inscrição anulada.")
        app.navegar("inscricoes")

    seccao_alterar = ft.Column(
        [
            ft.Text("Alterar ou anular", size=13, weight=ft.FontWeight.BOLD),
            ft.Row([seletor_inscricao], spacing=0),
            ft.Row([estado_alterar], spacing=0),
            ft.Row(
                [
                    common.botao("Guardar alteração", guardar_alteracao,
                                 icone=ft.Icons.SAVE),
                    common.botao("Anular inscrição", anular, principal=False,
                                 icone=ft.Icons.DELETE),
                ],
                spacing=10,
                wrap=True,
            ),
        ],
        spacing=8,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    # As três ações ficam lado a lado (empilhadas no telemóvel), numa faixa
    # compacta, para a tabela poder usar a largura toda e a altura restante.
    if app.mov:
        corpo_gestao: ft.Control = ft.Column(
            [seccao_nova, common.separador(), seccao_manual,
             common.separador(), seccao_alterar],
            spacing=10,
        )
    else:
        seccao_nova.expand = 3
        seccao_manual.expand = 5
        seccao_alterar.expand = 3
        corpo_gestao = ft.Row(
            [seccao_nova, seccao_manual, seccao_alterar],
            spacing=24,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

    bloco_gestao = common.cartao(
        ft.Text("Registar e alterar inscrições", size=15,
                weight=ft.FontWeight.BOLD),
        corpo_gestao,
        common.aviso(
            "A descentralização permite que cada professor registe as inscrições "
            "das suas turmas. Se o aluno ainda não existe na base de dados, use "
            "a secção «Inscrever aluno novo» para o registar e inscrever de uma "
            "só vez."
        ),
        espacamento=10,
        preenchimento=14,
        visivel=pode_gerir,
    )

    # Tabela + filtros no mesmo cartão, para a lista ocupar a altura livre.
    bloco_tabela = common.cartao(
        ft.Row([pesquisa, filtro_estado, filtro_escalao,
                common.botao("Pesquisar", carregar_tabela, principal=False,
                             icone=ft.Icons.SEARCH)],
               wrap=True, spacing=12,
               vertical_alignment=ft.CrossAxisAlignment.CENTER),
        area_tabela,
        espacamento=10,
        preenchimento=14,
        expandir=not app.mov,
    )

    titulo = common.titulo("Secretariado de inscrições")
    if app.mov:
        vista = common.pagina(
            titulo, area_resumo, bloco_tabela, bloco_gestao,
            mov=True, espacamento=14,
        )
    else:
        # A tabela fica com toda a largura e com a altura que sobra acima da
        # faixa de ações, que rola por dentro do cartão.
        area_tabela.expand = True
        area_tabela.scroll = ft.ScrollMode.AUTO
        vista = common.pagina(
            titulo, area_resumo, bloco_tabela, bloco_gestao,
            espacamento=12,
        )

    carregar_tabela()
    return vista
