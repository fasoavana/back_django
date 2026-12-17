from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('shop', '0003_catalogue_legal_avatar')]

    operations = [
        migrations.CreateModel(
            name='StoredMedia',
            fields=[
                ('name', models.CharField(max_length=255, primary_key=True, serialize=False)),
                ('content', models.BinaryField()),
            ],
        ),
    ]
