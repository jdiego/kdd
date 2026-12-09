import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("censo", "0006_area_tematica"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="HomologacaoAuditoria",
            fields=[
                ("id", models.AutoField(primary_key=True)),
                ("criado_em", models.DateTimeField(auto_now_add=True)),
                ("efeito", models.CharField(max_length=32)),
                ("autor", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ("area", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="censo.areatematica")),
                ("ciclo", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="censo.ciclo")),
            ],
            options={"ordering": ("criado_em",)},
        ),
    ]
