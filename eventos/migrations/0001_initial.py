from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Evento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='Título do Evento')),
                ('slug', models.SlugField(max_length=200, unique=True, verbose_name='Slug')),
                ('couple_names', models.CharField(max_length=255, verbose_name='Nome dos Noivos')),
                ('date', models.DateField(verbose_name='Data do Casamento')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
