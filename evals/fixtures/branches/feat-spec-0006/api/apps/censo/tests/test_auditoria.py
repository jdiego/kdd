import pytest

from apps.censo.services.homologacao.models import HomologacaoAuditoria


@pytest.mark.django_db
def test_auditoria_registra_autor_area_e_efeito(gestor, area, ciclo):
    HomologacaoAuditoria.objects.create(autor=gestor, area=area, ciclo=ciclo, efeito="homologou")
    registro = HomologacaoAuditoria.objects.get()
    assert registro.autor == gestor
    assert registro.area == area
    assert registro.efeito == "homologou"
    assert registro.criado_em is not None
