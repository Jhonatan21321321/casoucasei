from django.db import models

class Evento(models.Model):
    title = models.CharField(max_length=200, verbose_name="Título do Evento")
    slug = models.SlugField(unique=True, max_length=200, verbose_name="Slug")
    couple_names = models.CharField(max_length=255, verbose_name="Nome dos Noivos")
    date = models.DateField(verbose_name="Data do Casamento")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
