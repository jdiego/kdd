import pytest

from apps.censo.services.homologacao.models import HomologacaoAuditoria
from apps.censo.services.homologacao.servico import homologar


@pytest.mark.django_db
def test_rehomologar_nao_duplica_registro_mas_acumula_trilha(gestor, area, ciclo):
    homologar(autor=gestor, area=area, ciclo=ciclo)
    homologar(autor=gestor, area=area, ciclo=ciclo)

    area.refresh_from_db()
    assert area.homologada is True
    assert HomologacaoAuditoria.objects.count() == 2
    assert [r.efeito for r in HomologacaoAuditoria.objects.all()] == ["homologou", "sem-efeito"]
