"""Lembretes de homologação pendente.

Roda diariamente pelo agendador. Ninguém escreveu spec disso.
"""

from datetime import date, timedelta

from apps.censo.mensagens import enviar
from apps.censo.services.ciclo import areas_do_ciclo, ciclo_aberto

JANELA_DIAS = 15
REENVIO_DIAS = 5


def _gestor_da_area(area):
    """Gestor responsável pela área, ou None se ninguém está atribuído."""
    return area.gestor_atual


def areas_pendentes(ciclo):
    return [a for a in areas_do_ciclo(ciclo) if not a.homologada]


def disparar_lembretes(hoje=None):
    hoje = hoje or date.today()
    ciclo = ciclo_aberto()
    if ciclo is None:
        return 0

    faltam = (ciclo.fechamento - hoje).days
    if faltam > JANELA_DIAS:
        return 0

    enviados = 0
    for area in areas_pendentes(ciclo):
        gestor = _gestor_da_area(area)
        if gestor is None:
            # TODO: área sem gestor atribuído não recebe nada. Por enquanto pula.
            continue

        ultimo = area.ultimo_lembrete
        if ultimo and (hoje - ultimo) < timedelta(days=REENVIO_DIAS):
            continue

        enviar(
            destinatario=gestor,
            assunto=f"Homologação pendente — {area.nome}",
            corpo=(
                f"Faltam {faltam} dias para o fechamento do ciclo {ciclo.ano}. "
                f"A área {area.nome} ainda não foi homologada."
            ),
        )
        area.ultimo_lembrete = hoje
        area.save(update_fields=["ultimo_lembrete"])
        enviados += 1

    return enviados


def resumo_para_coordenacao(hoje=None):
    """Consumido pelo painel da coordenação central: quantas áreas seguem pendentes."""
    hoje = hoje or date.today()
    ciclo = ciclo_aberto()
    if ciclo is None:
        return {"pendentes": 0, "sem_gestor": 0}

    pendentes = areas_pendentes(ciclo)
    return {
        "pendentes": len(pendentes),
        # o painel usa este número para decidir se mostra o alerta vermelho
        "sem_gestor": len([a for a in pendentes if _gestor_da_area(a) is None]),
    }
