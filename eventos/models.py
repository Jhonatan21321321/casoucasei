from django.contrib.auth.hashers import make_password, check_password
from django.db import models
from django.core.exceptions import ValidationError

def validate_image_file(file):
    max_size_mb = 5
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f"O tamanho máximo permitido para o arquivo é {max_size_mb}MB.")
    
    ext = file.name.split('.')[-1].lower()
    if ext not in ['jpg', 'jpeg', 'png', 'webp']:
        raise ValidationError("Apenas imagens nos formatos JPG, PNG ou WEBP são permitidas.")

class Evento(models.Model):
    title = models.CharField(max_length=200, verbose_name="Título do Evento")
    slug = models.SlugField(unique=True, max_length=200, verbose_name="Slug (URL)")
    couple_names = models.CharField(max_length=255, verbose_name="Nome dos Noivos")
    couple_email = models.EmailField(blank=True, null=True, verbose_name="E-mail Principal do Casal (Legado)")
    couple_emails = models.TextField(blank=True, null=True, verbose_name="E-mails Google Autorizados (um por linha ou separados por vírgula)")
    couple_pin = models.CharField(max_length=128, blank=True, null=True, verbose_name="Senha do Painel (Hash)")
    pix_key = models.CharField(max_length=255, blank=True, null=True, verbose_name="Chave Pix (Global do Casal)")
    pix_key_type = models.CharField(max_length=50, blank=True, null=True, verbose_name="Tipo da Chave Pix")
    date = models.DateField(verbose_name="Data do Casamento")
    time = models.TimeField(blank=True, null=True, verbose_name="Horário")
    location_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="Nome do Local")
    location_address = models.TextField(blank=True, null=True, verbose_name="Endereço do Local")
    google_maps_url = models.URLField(blank=True, null=True, verbose_name="Link do Google Maps")
    story = models.TextField(blank=True, null=True, verbose_name="Nossa História")
    cover_image = models.ImageField(upload_to='eventos/covers/', validators=[validate_image_file], blank=True, null=True, verbose_name="Foto de Capa")
    style = models.CharField(max_length=50, blank=True, null=True, verbose_name="Estilo do Casamento")
    colors = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cores do Casamento")
    created_at = models.DateTimeField(auto_now_add=True)

    def set_password(self, raw_password):
        self.couple_pin = make_password(raw_password)
        self.save()

    def check_password(self, raw_password):
        if not self.couple_pin:
            return False
        return check_password(raw_password, self.couple_pin)

    def is_email_authorized(self, email):
        if not email:
            return False
        email_lower = email.strip().lower()
        if self.couple_email and self.couple_email.strip().lower() == email_lower:
            return True
        if self.couple_emails:
            # Separar por vírgula ou quebra de linha
            allowed = [e.strip().lower() for e in self.couple_emails.replace(',', '\n').split('\n') if e.strip()]
            if email_lower in allowed:
                return True
        return False

    def __str__(self):
        return self.title

class EventoFotoQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class EventoFotoManager(models.Manager):
    def get_queryset(self):
        return EventoFotoQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class CasouCaseiFotoGaleria(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='fotos_galeria', verbose_name="Evento")
    image = models.ImageField(upload_to='eventos/galeria/', validators=[validate_image_file], verbose_name="Foto da Galeria")
    caption = models.CharField(max_length=255, blank=True, null=True, verbose_name="Legenda")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventoFotoManager()

    def __str__(self):
        return f"Foto de {self.evento.title}"

class MensagemQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class MensagemManager(models.Manager):
    def get_queryset(self):
        return MensagemQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class CasouCaseiMensagem(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('APROVADO', 'Aprovado'),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='mensagens', verbose_name="Evento")
    author_name = models.CharField(max_length=150, verbose_name="Nome do Convidado")
    message = models.TextField(max_length=500, verbose_name="Mensagem")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = MensagemManager()

    def __str__(self):
        return f"{self.author_name} - {self.evento.title} ({self.status})"

class PresenteQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class PresenteManager(models.Manager):
    def get_queryset(self):
        return PresenteQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class CasouCaseiPresente(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='presentes', verbose_name="Evento")
    name = models.CharField(max_length=200, verbose_name="Nome do Presente")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor (R$)")
    image = models.ImageField(upload_to='eventos/presentes/', validators=[validate_image_file], blank=True, null=True, verbose_name="Foto do Presente")
    pix_key_override = models.CharField(max_length=255, blank=True, null=True, verbose_name="Chave Pix Específica (Opcional)")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PresenteManager()

    def __str__(self):
        return f"{self.name} - R$ {self.price} ({self.evento.title})"

class ContribuicaoPresenteQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(presente__evento=evento)

class ContribuicaoPresenteManager(models.Manager):
    def get_queryset(self):
        return ContribuicaoPresenteQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class CasouCaseiContribuicaoPresente(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente de Confirmação'),
        ('CONFIRMADO', 'Recebido'),
    ]

    presente = models.ForeignKey(CasouCaseiPresente, on_delete=models.CASCADE, related_name='contribuicoes', verbose_name="Presente")
    contributor_name = models.CharField(max_length=150, verbose_name="Nome do Convidado")
    message = models.TextField(max_length=300, blank=True, null=True, verbose_name="Recado Opcional")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ContribuicaoPresenteManager()

    def __str__(self):
        return f"{self.contributor_name} - {self.presente.name} ({self.get_status_display()})"
