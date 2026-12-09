from .models import HomologacaoAuditoria


def homologar(*, autor, area, ciclo):
    """Homologa uma área. Idempotente no registro; a trilha acumula (SPEC-0006, 2 e 3)."""
    ja_homologada = area.homologada
    if not ja_homologada:
        area.homologada = True
        area.save(update_fields=["homologada"])

    HomologacaoAuditoria.objects.create(
        autor=autor,
        area=area,
        ciclo=ciclo,
        efeito="sem-efeito" if ja_homologada else "homologou",
    )
    return area
