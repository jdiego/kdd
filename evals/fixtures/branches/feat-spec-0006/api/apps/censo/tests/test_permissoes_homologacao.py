import pytest

pytest.importorskip("apps.censo.services.permissoes.registry")


@pytest.mark.skip(reason="depende do escopo por area no registry")
def test_gestor_homologa_apenas_a_propria_area():
    ...


@pytest.mark.skip(reason="depende do escopo por area no registry")
def test_gestor_barrado_em_area_alheia():
    ...
