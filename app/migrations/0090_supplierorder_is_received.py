from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0089_supplierorderitem_note'),
    ]

    operations = [
        migrations.AddField(
            model_name='supplierorder',
            name='is_received',
            field=models.BooleanField(default=False),
        ),
    ]
