from ninja import Router

router = Router()


@router.post("/homologacoes")
def homologar_area(request, area_id: int):
    # TODO: aplicar o escopo por area do registry antes de delegar ao servico.
    # Sem isso qualquer gestor homologa qualquer area — nao subir assim.
    raise NotImplementedError("aguarda o escopo por area (#315)")
