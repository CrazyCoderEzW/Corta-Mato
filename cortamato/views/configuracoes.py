"""Vista de configurações da atividade e dos escalões etários."""

from __future__ import annotations

import flet as ft

from ..controllers.base import ErroValidacao, PermissaoNegada
from . import common

#: Campo, rótulo e largura na grelha de 12 colunas do formulário.
CHAVES_FORMULARIO = [
    ("designacao_atividade", "Designação da atividade",
     {"xs": 12, "sm": 6, "md": 6, "lg": 6}),
    ("edicao", "Edição (ex.: 2026/2027)", {"xs": 6, "sm": 3, "lg": 3}),
    ("data_prova", "Data da prova (dd/mm/aaaa)", {"xs": 6, "sm": 3, "lg": 3}),
    ("hora_partida", "Hora da primeira partida", {"xs": 6, "sm": 3, "lg": 3}),
    ("local", "Local da prova", {"xs": 12, "sm": 6, "lg": 6}),
    ("prazo_inscricoes", "Prazo de inscrições (dd/mm/aaaa)",
     {"xs": 6, "sm": 3, "lg": 3}),
    ("ano_referencia_idades", "Ano de referência das idades", {"xs": 6, "sm": 3, "lg": 3}),
    ("dorsais_inicio", "Primeiro dorsal", {"xs": 6, "sm": 3, "lg": 3}),
    ("apurados_por_escalao", "Apurados por escalão/sexo", {"xs": 6, "sm": 3, "lg": 3}),
    ("pontos_coletiva", "Elementos que pontuam por equipa", {"xs": 6, "sm": 3, "lg": 3}),
    ("email_remetente", "E-mail remetente das comunicações",
     {"xs": 12, "sm": 6, "md": 6, "lg": 4}),
]

#: Secções do formulário (título e campos, pela ordem de `CHAVES_FORMULARIO`).
GRUPOS_FORMULARIO = [
    ("Atividade e datas",
     ("designacao_atividade", "edicao", "data_prova", "hora_partida",
      "local", "prazo_inscricoes")),
    ("Regras de apuramento",
     ("ano_referencia_idades", "dorsais_inicio", "apurados_por_escalao",
      "pontos_coletiva", "email_remetente")),
]


def construir(app) -> ft.Control:
    page = app.page
    controlador = app.configuracoes
    valores = controlador.todas()

    # ------------------------------------------------------------------
    # Configuração da atividade
    # ------------------------------------------------------------------
    chaves_data = {"data_prova", "prazo_inscricoes"}
    campos: dict[str, object] = {}
    for chave, rotulo, colunas in CHAVES_FORMULARIO:
        # Sem largura fixa: cada campo estica para preencher a sua coluna.
        if chave in chaves_data:
            campos[chave] = common.campo_data(page, rotulo.replace(" (dd/mm/aaaa)", ""),
                                             valores.get(chave, ""), None, 1)
        else:
            campos[chave] = common.campo(rotulo, valores.get(chave, ""), None)

    # Campos brancos com contorno: destacam-se do cartão sem o tom acinzentado
    # do preenchimento por omissão.
    for item in campos.values():
        alvo = item.campo if isinstance(item, common.CampoData) else item
        alvo.height = 48
        alvo.fill_color = "#FFFFFF"
        alvo.border = ft.InputBorder.OUTLINE
        alvo.border_color = common.CINZA_BORDA

    def controlo(chave: str) -> ft.Control:
        item = campos[chave]
        return item.control if isinstance(item, common.CampoData) else item

    def guardar_atividade(_evento):
        try:
            controlador.guardar_atividade({chave: campo.value for chave, campo in campos.items()})
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Configuração da atividade guardada.")
        app.navegar("configuracoes")

    colunas_por_chave = {chave: colunas for chave, _r, colunas in CHAVES_FORMULARIO}

    def seccao(titulo: str, chaves: tuple[str, ...], extra=()) -> ft.Control:
        """Título pequeno + grelha de campos dessa secção."""
        celulas = [
            ft.Container(content=controlo(chave), col=colunas_por_chave[chave])
            for chave in chaves
        ]
        celulas.extend(extra)
        return ft.Column(
            [
                ft.Text(titulo.upper(), size=10, weight=ft.FontWeight.BOLD,
                        color=common.VERDE_TEXTO),
                ft.ResponsiveRow(
                    celulas,
                    spacing=12,
                    run_spacing=8,
                    # Alinhado em baixo para o botão ficar à altura do campo
                    # de e-mail, e não à altura do rótulo dele.
                    vertical_alignment=ft.CrossAxisAlignment.END if extra else None,
                ),
            ],
            spacing=8,
            tight=True,
        )

    # Botão guardar na linha do e-mail (que é mais estreito), aproveitando a
    # largura que fica livre ao lado dele.
    barra_acoes = ft.Container(
        content=common.botao("Guardar configuração", guardar_atividade,
                             icone=ft.Icons.SAVE),
        col={"xs": 12, "sm": 6, "md": 6, "lg": 8},
        alignment=ft.Alignment(-1, 1),
    )

    bloco_atividade = common.cartao(
        common.titulo_seccao("Dados da atividade", ft.Icons.EDIT_NOTE),
        common.subtitulo(
            "Informação usada no painel, nos dorsais, nas classificações e nas comunicações."
        ),
        *[seccao(titulo, chaves,
                 extra=[barra_acoes] if "email_remetente" in chaves else ())
          for titulo, chaves in GRUPOS_FORMULARIO],
        espacamento=10,
        preenchimento=14,
    )

    # ------------------------------------------------------------------
    # Escalões
    # ------------------------------------------------------------------
    escaloes = controlador.listar_escaloes()
    seletor = common.menu_suspenso(
        "Escalão existente",
        [(escalao["id"], f"{escalao['designacao']} — {'Masculino' if escalao['sexo'] == 'M' else 'Feminino'}")
         for escalao in escaloes],
        largura=None,
    )
    campo_designacao = common.campo("Designação", "", None)
    campo_sexo = common.menu_suspenso("Sexo", [("M", "Masculino"), ("F", "Feminino")],
                                      largura=None)
    campo_idade_min = common.campo("Idade mínima", "", None)
    campo_idade_max = common.campo("Idade máxima", "", None)
    campo_apurados = common.campo("Apurados", "6", None)
    campo_ativo = ft.Checkbox(label="Ativo", value=True)

    # Fundo branco sobre o cartão e altura comum: o menu suspenso é mais baixo
    # do que o campo de texto e, sem isto, as caixas da mesma linha não
    # alinhavam.
    for campo_escalao in (seletor, campo_designacao, campo_sexo,
                          campo_idade_min, campo_idade_max, campo_apurados):
        campo_escalao.width = None
        campo_escalao.expand = 1
        campo_escalao.height = 48
        campo_escalao.fill_color = "#FFFFFF"
        campo_escalao.border_color = common.CINZA_BORDA

    def carregar_escalao(_evento=None):
        if not seletor.value:
            return
        escolhido = next(
            (item for item in controlador.listar_escaloes()
             if str(item["id"]) == str(seletor.value)), None,
        )
        if not escolhido:
            return
        campo_designacao.value = escolhido["designacao"]
        campo_sexo.value = escolhido["sexo"]
        campo_idade_min.value = str(escolhido["idade_min"])
        campo_idade_max.value = str(escolhido["idade_max"])
        campo_apurados.value = str(escolhido["apurados"])
        campo_ativo.value = bool(escolhido["ativo"])
        page.update()

    seletor.on_change = carregar_escalao

    def limpar_escalao(_evento=None):
        seletor.value = None
        campo_designacao.value = ""
        campo_sexo.value = None
        campo_idade_min.value = ""
        campo_idade_max.value = ""
        campo_apurados.value = "6"
        campo_ativo.value = True
        page.update()

    def guardar_escalao(_evento):
        try:
            if seletor.value:
                controlador.atualizar_escalao(
                    int(seletor.value), campo_designacao.value or "", campo_sexo.value or "",
                    campo_idade_min.value or "", campo_idade_max.value or "",
                    campo_apurados.value or "0", bool(campo_ativo.value),
                )
            else:
                controlador.criar_escalao(
                    campo_designacao.value or "", campo_sexo.value or "",
                    campo_idade_min.value or "", campo_idade_max.value or "",
                    campo_apurados.value or "0",
                )
        except (ErroValidacao, PermissaoNegada) as erro:
            common.mensagem(page, str(erro), erro=True)
            return
        common.mensagem(page, "Escalão guardado.")
        # Recarrega a página para a tabela refletir o escalão guardado.
        app.navegar("configuracoes")

    # Duas colunas de campos, para o formulário não ficar muito alto ao lado
    # da tabela.
    grelha_escaloes = ft.Column(
        [
            ft.Row([seletor, campo_designacao], spacing=12),
            ft.Row([campo_sexo, campo_apurados], spacing=12),
            ft.Row([campo_idade_min, campo_idade_max], spacing=12),
        ],
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    bloco_formulario = common.cartao(
        common.titulo_seccao("Editar escalão", ft.Icons.EDIT_OUTLINED),
        common.subtitulo(
            "Escolha um escalão existente para alterar os seus dados ou preencha "
            "os campos para criar um novo."
        ),
        grelha_escaloes,
        ft.Row(
            [campo_ativo,
             common.botao("Guardar escalão", guardar_escalao, icone=ft.Icons.SAVE),
             common.botao("Limpar formulário", limpar_escalao, principal=False)],
            spacing=12,
            wrap=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        espacamento=10,
        preenchimento=14,
    )

    tabela_escaloes = common.tabela_expandida(
        ["Escalão", "Sexo", "Idades", "Apurados", "Ativo"],
        [[item["designacao"], "M" if item["sexo"] == "M" else "F",
          f"{item['idade_min']}-{item['idade_max']}", item["apurados"],
          "Sim" if item["ativo"] else "Não"] for item in escaloes],
        pesos=[2.4, 1, 1.6, 1.4, 1],
        densa=True,
    )

    # No ecrã largo a tabela ocupa a altura que sobra no cartão e rola dentro
    # dele, se houver mais escalões do que os que cabem.
    if app.mov:
        corpo_tabela: ft.Control = tabela_escaloes
    else:
        corpo_tabela = ft.Column([tabela_escaloes], spacing=0,
                                 scroll=ft.ScrollMode.AUTO, expand=True)

    bloco_lista = common.cartao(
        # Título e botão na mesma linha, para o cartão começar logo na tabela.
        ft.Row(
            [
                ft.Container(
                    content=common.titulo_seccao("Escalões etários por sexo",
                                                ft.Icons.CATEGORY),
                    expand=True,
                ),
                common.botao("Novo escalão", limpar_escalao, icone=ft.Icons.ADD),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        corpo_tabela,
        espacamento=10,
        preenchimento=14,
    )

    # Tabela à esquerda e formulário à direita. No telemóvel empilham, com o
    # formulário primeiro.
    if app.mov:
        return common.pagina(
            common.titulo("Configurações"),
            bloco_atividade,
            bloco_formulario,
            bloco_lista,
            mov=True,
            espacamento=12,
        )

    # Altura comum: os dois cartões começam e terminam no mesmo nível e
    # repartem o espaço que sobra abaixo do formulário da atividade. O
    # formulário deixa os botões no fundo e a tabela ocupa o espaço livre.
    for bloco in (bloco_lista, bloco_formulario):
        bloco.expand = 1
        bloco.content.tight = False
    bloco_formulario.content.controls.insert(-1, ft.Container(expand=True))
    bloco_escaloes = ft.Row(
        [bloco_lista, bloco_formulario],
        spacing=14,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return common.pagina(
        common.titulo("Configurações"),
        bloco_atividade,
        bloco_escaloes,
        espacamento=12,
    )
