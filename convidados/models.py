import uuid
from django.db import models
from eventos.models import Evento

class ConvidadoQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class ConvidadoManager(models.Manager):
    def get_queryset(self):
        return ConvidadoQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class Convidado(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('CONFIRMADO', 'Confirmado'),
        ('RECUSADO', 'Recusado'),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='convidados', verbose_name="Evento")
    name = models.CharField(max_length=255, verbose_name="Nome do Convidado")
    email = models.EmailField(blank=True, null=True, verbose_name="E-mail")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone")
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="Token RSVP")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status RSVP")
    plus_one_allowed = models.BooleanField(default=False, verbose_name="Permite Acompanhante")
    plus_one_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="Nome do Acompanhante")
    updated_at = models.DateTimeField(auto_now=True)

    objects = ConvidadoManager()

    def __str__(self):
        return f"{self.name} ({self.get_status_display()}) - {self.evento.title}"
