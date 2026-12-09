from django.db import models


class HomologacaoAuditoria(models.Model):
    """Trilha append-only de operações de homologação (SPEC-0006, regra 3)."""

    autor = models.ForeignKey("auth.User", on_delete=models.PROTECT)
    criado_em = models.DateTimeField(auto_now_add=True)
    area = models.ForeignKey("censo.AreaTematica", on_delete=models.PROTECT)
    ciclo = models.ForeignKey("censo.Ciclo", on_delete=models.PROTECT)
    efeito = models.CharField(max_length=32)  # "homologou" | "sem-efeito"

    class Meta:
        ordering = ("criado_em",)
