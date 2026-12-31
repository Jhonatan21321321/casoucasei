


from django.contrib.auth.hashers import make_password, check_password
from django.db import models


class ColaboradorEvento(models.Model):
    evento = models.ForeignKey('Evento', on_delete=models.CASCADE, related_name='colaboradores', verbose_name="Evento")
    email = models.EmailField(verbose_name="E-mail do Colaborador")
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Criado por")

    class Meta:
        unique_together = ('evento', 'email')
        verbose_name = "Colaborador do Evento"
        verbose_name_plural = "Colaboradores do Evento"

    def __str__(self):
        return f"{self.email} ({self.evento.title})"

from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

def validate_image_file(file):
    max_size_mb = 5
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f"O tamanho máximo permitido para o arquivo é {max_size_mb}MB.")
    
    ext = file.name.split('.')[-1].lower()
    if ext not in ['jpg', 'jpeg', 'png', 'webp']:
        raise ValidationError("Apenas imagens nos formatos JPG, PNG ou WEBP são permitidas.")

class UserProfile(models.Model):
    user = models.OneToOneField(get_user_model(), on_delete=models.CASCADE, related_name='profile', verbose_name="Usuário")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone")
    bio = models.TextField(blank=True, null=True, verbose_name="Sobre")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Perfil de {self.user.email}"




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
    trocas_endereco_count = models.PositiveIntegerField(default=0, verbose_name="Trocas de Endereço Realizadas")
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
        if self.colaboradores.filter(email=email_lower).exists():
            return True
        if self.couple_emails:
            allowed = [e.strip().lower() for e in self.couple_emails.replace(',', '\n').split('\n') if e.strip()]
            if email_lower in allowed:
                return True
        return False

    def is_creator(self, email):
        if not email:
            return False
        email_lower = email.strip().lower()
        if self.couple_email and self.couple_email.strip().lower() == email_lower:
            return True
        # Se couple_email não estiver preenchido, o primeiro colaborador ou o mais antigo é o criador
        prim = self.colaboradores.order_by('created_at', 'id').first()
        if prim and prim.email.strip().lower() == email_lower:
            return True
        if self.couple_emails:
            allowed = [e.strip().lower() for e in self.couple_emails.replace(',', '\n').split('\n') if e.strip()]
            if allowed and allowed[0] == email_lower:
                return True
        return False


    def create_default_pages(self):
        defaults = [
            ("Página inicial", "inicio", True, True, 0),
            ("Nossa história", "nossa-historia", True, False, 1),
            ("Mensagens aos noivos", "mensagens", True, False, 2),
            ("Cerimônia", "cerimonia", True, False, 3),
            ("Festa", "festa", True, False, 4),
            ("Dicas", "dicas", True, False, 5),
            ("Sobre os padrinhos", "padrinhos", True, False, 6),
        ]
        for title, slug, is_active, is_home, order in defaults:
            Pagina.objects.get_or_create(
                evento=self,
                slug=slug,
                defaults={'title': title, 'is_active': is_active, 'is_home': is_home, 'order': order}
            )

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
        ('REMOVIDO', 'Removido'),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='mensagens', verbose_name="Evento")
    author_name = models.CharField(max_length=150, verbose_name="Nome do Convidado")
    message = models.TextField(max_length=500, verbose_name="Mensagem")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = MensagemManager()

    def __str__(self):
        return f"{self.author_name} - {self.evento.title} ({self.status})"

class ConfigMensagens(models.Model):
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='config_mensagens', verbose_name="Evento")
    moderate_messages = models.BooleanField(default=True, verbose_name="Moderar antes de publicar")
    show_messages_home = models.BooleanField(default=True, verbose_name="Exibir mensagens na página inicial")

    def __str__(self):
        return f"ConfigMensagens de {self.evento.title}"

class ConviteDigital(models.Model):
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='convite_digital', verbose_name="Evento")
    
    # Published
    pub_model_name = models.CharField(max_length=50, default='classico')
    pub_couple_names = models.CharField(max_length=255, blank=True, null=True)
    pub_opening_text = models.CharField(max_length=255, default='Convidam para a celebração do seu casamento')
    pub_location = models.CharField(max_length=255, blank=True, null=True)
    pub_date_time = models.CharField(max_length=255, blank=True, null=True)
    pub_message = models.TextField(blank=True, null=True)
    pub_rsvp_button_text = models.CharField(max_length=100, default='Confirmar presença')
    pub_gifts_button_text = models.CharField(max_length=100, default='Lista de presentes')
    pub_background_image = models.ImageField(upload_to='eventos/convite_digital/pub/', blank=True, null=True)
    pub_background_color = models.CharField(max_length=50, default='#ffffff')
    pub_font = models.CharField(max_length=50, default='classic')
    pub_primary_color = models.CharField(max_length=50, default='#e11d48')

    # Draft
    draft_model_name = models.CharField(max_length=50, default='classico')
    draft_couple_names = models.CharField(max_length=255, blank=True, null=True)
    draft_opening_text = models.CharField(max_length=255, default='Convidam para a celebração do seu casamento')
    draft_location = models.CharField(max_length=255, blank=True, null=True)
    draft_date_time = models.CharField(max_length=255, blank=True, null=True)
    draft_message = models.TextField(blank=True, null=True)
    draft_rsvp_button_text = models.CharField(max_length=100, default='Confirmar presença')
    draft_gifts_button_text = models.CharField(max_length=100, default='Lista de presentes')
    draft_background_image = models.ImageField(upload_to='eventos/convite_digital/draft/', blank=True, null=True)
    draft_background_color = models.CharField(max_length=50, default='#ffffff')
    draft_font = models.CharField(max_length=50, default='classic')
    draft_primary_color = models.CharField(max_length=50, default='#e11d48')
    has_draft = models.BooleanField(default=False)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Convite Digital de {self.evento.title}"

    @classmethod
    def get_or_create_for_evento(cls, evento):
        obj, created = cls.objects.get_or_create(
            evento=evento,
            defaults={
                'pub_couple_names': evento.couple_names,
                'pub_location': evento.location_name,
                'pub_date_time': f"{evento.date.strftime('%d/%m/%Y')} {evento.time.strftime('%H:%M') if evento.time else ''}".strip(),
                'draft_couple_names': evento.couple_names,
                'draft_location': evento.location_name,
                'draft_date_time': f"{evento.date.strftime('%d/%m/%Y')} {evento.time.strftime('%H:%M') if evento.time else ''}".strip(),
            }
        )
        return obj

    def get_preview_data(self):
        if self.has_draft:
            return {
                'model_name': self.draft_model_name,
                'couple_names': self.draft_couple_names or self.evento.couple_names,
                'opening_text': self.draft_opening_text,
                'location': self.draft_location or self.evento.location_name,
                'date_time': self.draft_date_time,
                'message': self.draft_message,
                'rsvp_button_text': self.draft_rsvp_button_text,
                'gifts_button_text': self.draft_gifts_button_text,
                'background_image': self.draft_background_image or self.pub_background_image,
                'background_color': self.draft_background_color,
                'font': self.draft_font,
                'primary_color': self.draft_primary_color,
            }
        return self.get_public_data()

    def get_public_data(self):
        return {
            'model_name': self.pub_model_name,
            'couple_names': self.pub_couple_names or self.evento.couple_names,
            'opening_text': self.pub_opening_text,
            'location': self.pub_location or self.evento.location_name,
            'date_time': self.pub_date_time,
            'message': self.pub_message,
            'rsvp_button_text': self.pub_rsvp_button_text,
            'gifts_button_text': self.pub_gifts_button_text,
            'background_image': self.pub_background_image,
            'background_color': self.pub_background_color,
            'font': self.pub_font,
            'primary_color': self.pub_primary_color,
        }

    def publish_draft(self):
        self.pub_model_name = self.draft_model_name
        self.pub_couple_names = self.draft_couple_names or self.evento.couple_names
        self.pub_opening_text = self.draft_opening_text
        self.pub_location = self.draft_location
        self.pub_date_time = self.draft_date_time
        self.pub_message = self.draft_message
        self.pub_rsvp_button_text = self.draft_rsvp_button_text
        self.pub_gifts_button_text = self.draft_gifts_button_text
        if self.draft_background_image:
            self.pub_background_image = self.draft_background_image
        self.pub_background_color = self.draft_background_color
        self.pub_font = self.draft_font
        self.pub_primary_color = self.draft_primary_color
        self.has_draft = False
        self.save()

    def discard_draft(self):
        self.draft_model_name = self.pub_model_name
        self.draft_couple_names = self.pub_couple_names or self.evento.couple_names
        self.draft_opening_text = self.pub_opening_text
        self.draft_location = self.pub_location
        self.draft_date_time = self.pub_date_time
        self.draft_message = self.pub_message
        self.draft_rsvp_button_text = self.pub_rsvp_button_text
        self.draft_gifts_button_text = self.pub_gifts_button_text
        self.draft_background_image = self.pub_background_image
        self.draft_background_color = self.pub_background_color
        self.draft_font = self.pub_font
        self.draft_primary_color = self.pub_primary_color
        self.has_draft = False
        self.save()

class PresenteQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class PresenteManager(models.Manager):
    def get_queryset(self):
        return PresenteQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)


from urllib.parse import urlparse
from django.utils.html import format_html
from django.templatetags.static import static

def validate_catalog_image_url(url):
    if not url:
        return
    if not url.startswith('https://'):
        raise ValidationError("A URL da imagem deve utilizar HTTPS (http, javascript: e data: são rejeitados).")
    if ' ' in url:
        raise ValidationError("A URL não pode conter espaços.")
    parsed = urlparse(url)
    if not parsed.netloc:
        raise ValidationError("URL inválida.")
    if '@' in parsed.netloc or '@' in parsed.path:
        raise ValidationError("URL não pode conter credenciais.")
    netloc = parsed.netloc.split(':')[0]
    if '.' not in netloc and netloc != 'localhost':
        raise ValidationError("Domínio inválido na URL.")


class CatalogoPresente(models.Model):
    class CategoriaCatalogo(models.TextChoices):
        COZINHA = 'cozinha', 'Cozinha'
        ELETRODOMESTICOS_ELETRONICOS = 'eletrodomesticos-e-eletronicos', 'Eletrodomésticos e Eletrônicos'
        ELETROPORTATEIS = 'eletroportateis', 'Eletroportáteis'
        CAMA_ENXOVAL = 'cama-e-enxoval', 'Cama e Enxoval'
        BANHEIRO = 'banheiro', 'Banheiro'
        MOVEIS = 'moveis', 'Móveis'
        SALA = 'sala', 'Sala'
        LAVANDERIA = 'lavanderia', 'Lavanderia'
        FERRAMENTAS = 'ferramentas', 'Ferramentas'
        AREA_EXTERNA = 'area-externa', 'Área Externa'
        OUTROS = 'outros', 'Outros'

    name = models.CharField(max_length=200, verbose_name="Nome do Presente")
    description = models.TextField(blank=True, null=True, verbose_name="Descrição")
    category = models.CharField(
        max_length=100,
        choices=CategoriaCatalogo.choices,
        default=CategoriaCatalogo.OUTROS,
        verbose_name="Categoria"
    )
    suggested_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Preço Sugerido (R$)")
    image = models.ImageField(upload_to='catalogo/', validators=[validate_image_file], blank=True, null=True, verbose_name="Foto do Catálogo")
    imagem_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="URL da Imagem")
    largura = models.PositiveIntegerField(blank=True, null=True, verbose_name="Largura (px)")
    altura = models.PositiveIntegerField(blank=True, null=True, verbose_name="Altura (px)")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Item de Catálogo de Presentes"
        verbose_name_plural = "Catálogo Global de Presentes"

    def clean(self):
        super().clean()
        if self.imagem_url:
            validate_catalog_image_url(self.imagem_url)
        valid_choices = [c[0] for c in self.CategoriaCatalogo.choices]
        if self.category not in valid_choices:
            raise ValidationError({'category': 'Categoria inválida.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def imagem_exibicao(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        if self.imagem_url:
            return self.imagem_url
        return static('img/presente-padrao.svg')

    @property
    def render_img_tag(self):
        fallback = static('img/presente-padrao.svg')
        src = self.imagem_exibicao
        w = f'width="{self.largura}"' if self.largura else ''
        h = f'height="{self.altura}"' if self.altura else ''
        style = '' if (self.largura and self.altura) else 'aspect-ratio: 1/1; object-fit: cover;'
        if style:
            return format_html(
                '<img src="{}" alt="{}" loading="lazy" decoding="async" {} {} style="{}" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=\'{}\';" />',
                src, self.name, w, h, style, fallback
            )
        return format_html(
            '<img src="{}" alt="{}" loading="lazy" decoding="async" {} {} referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=\'{}\';" />',
            src, self.name, w, h, fallback
        )

    def __str__(self):
        return f"{self.name} - R$ {self.suggested_price}"


class CasouCaseiPresente(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='presentes', verbose_name="Evento")
    catalogo_item = models.ForeignKey(CatalogoPresente, on_delete=models.CASCADE, null=True, blank=True, related_name='presentes_escolhidos', verbose_name="Item do Catálogo")
    name = models.CharField(max_length=200, verbose_name="Nome do Presente")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor (R$)")
    category = models.CharField(max_length=100, default='Outros', verbose_name="Categoria")
    description = models.TextField(blank=True, null=True, verbose_name="Descrição")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    image = models.ImageField(upload_to='eventos/presentes/', validators=[validate_image_file], blank=True, null=True, verbose_name="Foto do Presente")
    pix_key_override = models.CharField(max_length=255, blank=True, null=True, verbose_name="Chave Pix Específica (Opcional)")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PresenteManager()

    @property
    def imagem_exibicao(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        if self.catalogo_item:
            return self.catalogo_item.imagem_exibicao
        return static('img/presente-padrao.svg')

    @property
    def largura(self):
        if self.image and hasattr(self.image, 'width'):
            return self.image.width
        if self.catalogo_item:
            return self.catalogo_item.largura
        return None

    @property
    def altura(self):
        if self.image and hasattr(self.image, 'height'):
            return self.image.height
        if self.catalogo_item:
            return self.catalogo_item.altura
        return None

    @property
    def render_img_tag(self):
        fallback = static('img/presente-padrao.svg')
        src = self.imagem_exibicao
        w = f'width="{self.largura}"' if self.largura else ''
        h = f'height="{self.altura}"' if self.altura else ''
        style = '' if (self.largura and self.altura) else 'aspect-ratio: 1/1; object-fit: cover;'
        if style:
            return format_html(
                '<img src="{}" alt="{}" loading="lazy" decoding="async" {} {} style="{}" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=\'{}\';" />',
                src, self.name, w, h, style, fallback
            )
        return format_html(
            '<img src="{}" alt="{}" loading="lazy" decoding="async" {} {} referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=\'{}\';" />',
            src, self.name, w, h, fallback
        )

    def __str__(self):
        return f"{self.name} - R$ {self.price} ({self.evento.title})"

class ConfigPresentes(models.Model):
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='config_presentes', verbose_name="Evento")
    guest_count = models.IntegerField(blank=True, null=True, verbose_name="Quantidade de Convidados")
    min_gift_price = models.DecimalField(max_digits=10, decimal_places=2, default=100.00, verbose_name="Valor Mínimo")
    pix_key_type = models.CharField(max_length=50, blank=True, null=True, verbose_name="Tipo da Chave Pix")
    pix_key = models.CharField(max_length=255, blank=True, null=True, verbose_name="Chave Pix")
    pix_receiver_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="Nome do Recebedor")
    pix_city = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cidade")
    
    sorting = models.CharField(max_length=50, default='price_asc', verbose_name="Ordenação")
    filter_category = models.BooleanField(default=True, verbose_name="Filtro por Categoria")
    show_purchased = models.BooleanField(default=True, verbose_name="Mostrar Comprados")
    message_card = models.BooleanField(default=True, verbose_name="Cartão de Mensagem")

    def __str__(self):
        return f"ConfigPresentes de {self.evento.title}"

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
    transaction_id = models.CharField(max_length=255, blank=True, null=True, verbose_name="ID da Transação InfinitePay")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ContribuicaoPresenteManager()

    def __str__(self):
        return f"{self.contributor_name} - {self.presente.name} ({self.get_status_display()})"


class PedidoPresente(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('CONFIRMADO', 'Confirmado'),
        ('CANCELADO', 'Cancelado'),
    ]
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='pedidos', verbose_name="Evento")
    name = models.CharField(max_length=150, verbose_name="Nome do Convidado")
    email = models.EmailField(verbose_name="E-mail")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone")
    message = models.TextField(max_length=500, blank=True, null=True, verbose_name="Mensagem")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Valor Total")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDENTE', verbose_name="Status")
    transaction_id = models.CharField(max_length=255, blank=True, null=True, verbose_name="ID da Transação InfinitePay")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido #{self.id} - {self.name} ({self.evento.title}) - R$ {self.total_amount}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(PedidoPresente, on_delete=models.CASCADE, related_name='itens', verbose_name="Pedido")
    presente = models.ForeignKey(CasouCaseiPresente, on_delete=models.CASCADE, related_name='itens_pedido', verbose_name="Presente")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantidade")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Preço Unitário (Banco)")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Subtotal")

    def __str__(self):
        return f"{self.quantity}x {self.presente.name} (R$ {self.price})"


class InfinitePayWebhookLog(models.Model):
    transaction_id = models.CharField(max_length=255, blank=True, null=True, verbose_name="ID da Transação")
    status = models.CharField(max_length=100, blank=True, null=True, verbose_name="Status")
    payload = models.TextField(verbose_name="Payload JSON")
    processed = models.BooleanField(default=False, verbose_name="Processado")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Log de Webhook InfinitePay"
        verbose_name_plural = "Logs de Webhook InfinitePay"
        ordering = ['-created_at']

    def __str__(self):
        return f"Webhook {self.transaction_id} - {self.status} ({self.created_at})"

class PaginaQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class PaginaManager(models.Manager):
    def get_queryset(self):
        return PaginaQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class Pagina(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='paginas', verbose_name="Evento")
    title = models.CharField(max_length=150, verbose_name="Título da Página")
    slug = models.SlugField(max_length=150, verbose_name="Slug")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")
    is_home = models.BooleanField(default=False, verbose_name="Página Inicial")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PaginaManager()

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.title} ({self.evento.title})"

class BlocoPagina(models.Model):
    TIPO_CHOICES = [
        ('CAPA', 'Capa (Imagem Principal)'),
        ('TEXTO', 'Texto'),
        ('IMAGEM', 'Imagem'),
    ]

    pagina = models.ForeignKey(Pagina, on_delete=models.CASCADE, related_name='blocos', verbose_name="Página")
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='TEXTO', verbose_name="Tipo de Bloco")
    content = models.TextField(blank=True, null=True, verbose_name="Conteúdo / Legenda")
    image = models.ImageField(upload_to='eventos/blocos/', validators=[validate_image_file], blank=True, null=True, verbose_name="Imagem")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Bloco {self.tipo} - {self.pagina.title}"

class ConfigLayout(models.Model):
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='config_layout', verbose_name="Evento")
    
    # Published
    pub_couple_names = models.CharField(max_length=255, blank=True, null=True)
    pub_date = models.DateField(blank=True, null=True)
    pub_cover_image = models.ImageField(upload_to='eventos/covers/pub/', blank=True, null=True)
    pub_font = models.CharField(max_length=50, default='classic')
    pub_primary_color = models.CharField(max_length=50, default='#e11d48')
    pub_secondary_color = models.CharField(max_length=50, default='#475569')
    pub_template = models.CharField(max_length=50, default='classico')
    pub_font_couple = models.CharField(max_length=50, default='classic')
    pub_font_titles = models.CharField(max_length=50, default='classic')
    pub_font_menu = models.CharField(max_length=50, default='classic')
    pub_font_texts = models.CharField(max_length=50, default='classic')
    pub_show_menu_label = models.BooleanField(default=True)
    pub_modules = models.TextField(default='contagem,boas_vindas,foto_casal,mural,presentes,confirmacao')

    # Draft (Rascunho)
    draft_couple_names = models.CharField(max_length=255, blank=True, null=True)
    draft_date = models.DateField(blank=True, null=True)
    draft_cover_image = models.ImageField(upload_to='eventos/covers/draft/', blank=True, null=True)
    draft_font = models.CharField(max_length=50, default='classic')
    draft_primary_color = models.CharField(max_length=50, default='#e11d48')
    draft_secondary_color = models.CharField(max_length=50, default='#475569')
    draft_template = models.CharField(max_length=50, default='classico')
    draft_font_couple = models.CharField(max_length=50, default='classic')
    draft_font_titles = models.CharField(max_length=50, default='classic')
    draft_font_menu = models.CharField(max_length=50, default='classic')
    draft_font_texts = models.CharField(max_length=50, default='classic')
    draft_show_menu_label = models.BooleanField(default=True)
    draft_modules = models.TextField(default='contagem,boas_vindas,foto_casal,mural,presentes,confirmacao')

    has_draft = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"ConfigLayout de {self.evento.title}"

    @classmethod
    def get_or_create_for_evento(cls, evento):
        obj, created = cls.objects.get_or_create(
            evento=evento,
            defaults={
                'pub_couple_names': evento.couple_names,
                'pub_date': evento.date,
                'pub_cover_image': evento.cover_image,
                'draft_couple_names': evento.couple_names,
                'draft_date': evento.date,
                'draft_cover_image': evento.cover_image,
            }
        )
        return obj

    def get_preview_data(self):
        if self.has_draft:
            return {
                'couple_names': self.draft_couple_names or self.evento.couple_names,
                'date': self.draft_date or self.evento.date,
                'cover_image': self.draft_cover_image or self.evento.cover_image,
                'font': self.draft_font,
                'primary_color': self.draft_primary_color,
                'secondary_color': self.draft_secondary_color,
                'template': self.draft_template,
                'font_couple': self.draft_font_couple,
                'font_titles': self.draft_font_titles,
                'font_menu': self.draft_font_menu,
                'font_texts': self.draft_font_texts,
                'show_menu_label': self.draft_show_menu_label,
                'modules': self.draft_modules,
            }
        return self.get_public_data()

    def get_public_data(self):
        return {
            'couple_names': self.pub_couple_names or self.evento.couple_names,
            'date': self.pub_date or self.evento.date,
            'cover_image': self.pub_cover_image or self.evento.cover_image,
            'font': self.pub_font,
            'primary_color': self.pub_primary_color,
            'secondary_color': self.pub_secondary_color,
            'template': self.pub_template,
            'font_couple': self.pub_font_couple,
            'font_titles': self.pub_font_titles,
            'font_menu': self.pub_font_menu,
            'font_texts': self.pub_font_texts,
            'show_menu_label': self.pub_show_menu_label,
            'modules': self.pub_modules,
        }

    def publish_draft(self):
        self.pub_couple_names = self.draft_couple_names or self.evento.couple_names
        self.pub_date = self.draft_date or self.evento.date
        if self.draft_cover_image:
            self.pub_cover_image = self.draft_cover_image
        self.pub_font = self.draft_font
        self.pub_primary_color = self.draft_primary_color
        self.pub_secondary_color = self.draft_secondary_color
        self.pub_template = self.draft_template
        self.pub_font_couple = self.draft_font_couple
        self.pub_font_titles = self.draft_font_titles
        self.pub_font_menu = self.draft_font_menu
        self.pub_font_texts = self.draft_font_texts
        self.pub_show_menu_label = self.draft_show_menu_label
        self.pub_modules = self.draft_modules
        
        self.evento.couple_names = self.pub_couple_names
        if self.pub_date:
            self.evento.date = self.pub_date
        if self.pub_cover_image:
            self.evento.cover_image = self.pub_cover_image
        self.evento.save()

        self.has_draft = False
        self.save()

    def discard_draft(self):
        self.draft_couple_names = self.pub_couple_names or self.evento.couple_names
        self.draft_date = self.pub_date or self.evento.date
        self.draft_cover_image = self.pub_cover_image or self.evento.cover_image
        self.draft_font = self.pub_font
        self.draft_primary_color = self.pub_primary_color
        self.draft_secondary_color = self.pub_secondary_color
        self.draft_template = self.pub_template
        self.draft_font_couple = self.pub_font_couple
        self.draft_font_titles = self.pub_font_titles
        self.draft_font_menu = self.pub_font_menu
        self.draft_font_texts = self.pub_font_texts
        self.draft_show_menu_label = self.pub_show_menu_label
        self.draft_modules = self.pub_modules
        self.has_draft = False
        self.save()

from PIL import Image
import io
from django.core.files.base import ContentFile

def process_album_image(uploaded_file):
    max_size_mb = 10
    if uploaded_file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f"O tamanho máximo permitido para o arquivo é {max_size_mb}MB.")
    
    try:
        img = Image.open(uploaded_file)
        img.verify()
    except Exception:
        raise ValidationError("Arquivo de imagem inválido ou corrompido.")
    
    uploaded_file.seek(0)
    img = Image.open(uploaded_file)
    
    if img.format not in ['JPEG', 'PNG', 'WEBP']:
        raise ValidationError("Formato de imagem não suportado. Use JPG, PNG ou WEBP.")
    
    data = list(img.getdata())
    clean_img = Image.new(img.mode, img.size)
    clean_img.putdata(data)
    
    max_dim = 1600
    if clean_img.width > max_dim or clean_img.height > max_dim:
        clean_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    
    output_format = 'JPEG'
    ext = 'jpg'
    if img.format == 'PNG':
        output_format = 'PNG'
        ext = 'png'
    elif img.format == 'WEBP':
        output_format = 'WEBP'
        ext = 'webp'
    elif clean_img.mode in ('RGBA', 'LA') or (clean_img.mode == 'P' and 'transparency' in clean_img.info):
        output_format = 'JPEG'
        clean_img = clean_img.convert('RGB')
        ext = 'jpg'

    buffer = io.BytesIO()
    clean_img.save(buffer, format=output_format, quality=88, optimize=True)
    buffer.seek(0)
    
    filename = f"album_{uploaded_file.name.rsplit('.', 1)[0]}.{ext}"
    return ContentFile(buffer.read(), name=filename)

class AlbumFotoQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class AlbumFotoManager(models.Manager):
    def get_queryset(self):
        return AlbumFotoQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class AlbumFoto(models.Model):
    ESTILO_EXIBICAO_CHOICES = [
        ('grade', 'Grade'),
        ('mosaico', 'Mosaico'),
        ('carrossel', 'Carrossel'),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='albuns', verbose_name="Evento")
    title = models.CharField(max_length=150, verbose_name="Título do Álbum")
    description = models.TextField(blank=True, null=True, verbose_name="Descrição")
    pagina_vinculada = models.ForeignKey(Pagina, on_delete=models.SET_NULL, null=True, blank=True, related_name='albuns_vinculados', verbose_name="Página Vinculada")
    estilo_exibicao = models.CharField(max_length=20, choices=ESTILO_EXIBICAO_CHOICES, default='grade', verbose_name="Estilo de Exibição")
    cover_foto = models.ForeignKey('FotoAlbum', on_delete=models.SET_NULL, null=True, blank=True, related_name='+', verbose_name="Foto de Capa")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = AlbumFotoManager()

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.evento.title})"

class FotoAlbum(models.Model):
    album = models.ForeignKey(AlbumFoto, on_delete=models.CASCADE, related_name='fotos', verbose_name="Álbum")
    image = models.ImageField(upload_to='eventos/albuns/', verbose_name="Imagem")
    caption = models.CharField(max_length=255, blank=True, null=True, verbose_name="Legenda")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Foto {self.id} de {self.album.title}"

class EnqueteQuerySet(models.QuerySet):
    def for_evento(self, evento):
        return self.filter(evento=evento)

class EnqueteManager(models.Manager):
    def get_queryset(self):
        return EnqueteQuerySet(self.model, using=self._db)

    def for_evento(self, evento):
        return self.get_queryset().for_evento(evento)

class Enquete(models.Model):
    TIPO_CHOICES = [
        ('unica', 'Uma opção'),
        ('multipla', 'Várias opções'),
    ]
    MOSTRAR_RESULTADO_CHOICES = [
        ('sempre', 'Sempre visível'),
        ('apos_votar', 'Somente após votar'),
        ('nunca', 'Oculto (Só encerrada)'),
    ]

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='enquetes', verbose_name="Evento")
    question = models.CharField(max_length=200, verbose_name="Pergunta")
    tipo_resposta = models.CharField(max_length=20, choices=TIPO_CHOICES, default='unica', verbose_name="Tipo de Resposta")
    mostrar_resultado = models.CharField(max_length=20, choices=MOSTRAR_RESULTADO_CHOICES, default='apos_votar', verbose_name="Mostrar Resultado")
    is_aberta = models.BooleanField(default=True, verbose_name="Aberta para Votação")
    pagina_vinculada = models.ForeignKey(Pagina, on_delete=models.SET_NULL, null=True, blank=True, related_name='enquetes_vinculadas', verbose_name="Página Vinculada")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EnqueteManager()

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.question} ({self.evento.title})"

    def total_votos(self):
        return VotoEnquete.objects.filter(enquete=self).count()

class OpcaoEnquete(models.Model):
    enquete = models.ForeignKey(Enquete, on_delete=models.CASCADE, related_name='opcoes', verbose_name="Enquete")
    text = models.CharField(max_length=80, verbose_name="Opção")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordem")

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.text

    def total_votos(self):
        return self.votos.count()

    def percentual(self):
        total = self.enquete.total_votos()
        if total == 0:
            return 0
        return round((self.total_votos() / total) * 100, 1)

class VotoEnquete(models.Model):
    enquete = models.ForeignKey(Enquete, on_delete=models.CASCADE, related_name='votos', verbose_name="Enquete")
    opcao = models.ForeignKey(OpcaoEnquete, on_delete=models.CASCADE, related_name='votos', verbose_name="Opção")
    voter_identifier = models.CharField(max_length=255, verbose_name="Identificador do Eleitor")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('enquete', 'voter_identifier')

    def __str__(self):
        return f"Voto em {self.enquete.question}"

class SlugAntigo(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='slugs_antigos', verbose_name="Evento")
    slug = models.SlugField(unique=True, max_length=200, verbose_name="Slug Antigo")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.slug} -> {self.evento.title}"

class ConfigEvento(models.Model):
    COMPRADOS_CHOICES = [
        ('nao_exibir', 'Não exibir'),
        ('manter_permitir_nova', 'Manter e permitir nova compra'),
        ('manter_comprado', 'Manter com status comprado'),
        ('manter_comprado_ocultar_preco', 'Manter com status comprado e ocultar o preço'),
    ]

    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='config_evento', verbose_name="Evento")
    
    # 1. Geral
    selo_casados = models.BooleanField(default=True)
    contagem_regressiva = models.BooleanField(default=True)
    contador_visitas = models.BooleanField(default=True)
    visitas_count = models.PositiveIntegerField(default=0)
    social_menu = models.BooleanField(default=True)
    social_footer = models.BooleanField(default=True)
    botao_whatsapp = models.BooleanField(default=True)

    # 2. Conteúdo
    permitir_publicacoes = models.BooleanField(default=True)
    moderacao_mensagens = models.BooleanField(default=False)

    # 3. Notificações
    notif_rsvp = models.BooleanField(default=True)
    notif_mensagem = models.BooleanField(default=True)
    notif_presente = models.BooleanField(default=True)
    notif_resumo = models.BooleanField(default=False)

    # 4. Lista de presentes
    presentes_exibicao = models.CharField(max_length=20, default='grade') # grade ou lista
    presentes_ordenacao = models.BooleanField(default=True)
    presentes_filtros_categoria = models.BooleanField(default=True)
    presentes_filtros_preco = models.BooleanField(default=True)
    presentes_comprados_status = models.CharField(max_length=40, default='manter_comprado', choices=COMPRADOS_CHOICES)
    presentes_cartao_mensagem = models.BooleanField(default=True)

    # 5. Mensagens
    mensagem_agradecimento = models.TextField(blank=True, null=True, default='Muito obrigado pelo carinho e por fazer parte da nossa história!')

    # 7. Privacidade
    aparecer_buscas = models.BooleanField(default=True)
    evento_privado = models.BooleanField(default=False)
    senha_privada_hash = models.CharField(max_length=128, blank=True, null=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"ConfigEvento de {self.evento.title}"

    @classmethod
    def get_or_create_for_evento(cls, evento):
        obj, created = cls.objects.get_or_create(evento=evento)
        return obj

    def set_senha_privada(self, raw_password):
        if raw_password:
            self.senha_privada_hash = make_password(raw_password)
        else:
            self.senha_privada_hash = None
        self.save()

    def check_senha_privada(self, raw_password):
        if not self.senha_privada_hash:
            return True
        if not raw_password:
            return False
        return check_password(raw_password, self.senha_privada_hash)

class ConfigRSVP(models.Model):
    TIPO_CHOICES = [
        ('aberta', 'Confirmação aberta'),
        ('reservada', 'Confirmação reservada'),
    ]

    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='config_rsvp', verbose_name="Evento")
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='aberta', verbose_name="Tipo de RSVP")
    titulo_evento = models.CharField(max_length=200, blank=True, null=True, verbose_name="Título do Evento RSVP")
    data_evento = models.DateField(blank=True, null=True, verbose_name="Data do Evento")
    horario_evento = models.TimeField(blank=True, null=True, verbose_name="Horário")
    fuso_horario = models.CharField(max_length=50, default='Brasília (GMT-3)', verbose_name="Fuso Horário")
    pagina_vinculada = models.ForeignKey(Pagina, on_delete=models.SET_NULL, null=True, blank=True, related_name='rsvp_vinculado', verbose_name="Página Vinculada")
    paginas_vinculadas = models.ManyToManyField(Pagina, blank=True, related_name='configs_rsvp', verbose_name="Páginas Vinculadas")
    
    # Acompanhantes & Faixa Etária
    pedir_nome_acompanhantes = models.BooleanField(default=True, verbose_name="Pedir nome de cada acompanhante")
    faixa_etaria_ativo = models.BooleanField(default=False, verbose_name="Grupos de faixa etária ativos")
    limite_criancas = models.PositiveIntegerField(default=5, verbose_name="Limite de crianças")
    
    # Comunicação
    divulgar_lista_presentes = models.BooleanField(default=True, verbose_name="Divulgar lista de presentes após confirmar")
    notificar_casal_email = models.BooleanField(default=True, verbose_name="Notificar casal por e-mail")

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"ConfigRSVP de {self.evento.title}"

    @classmethod
    def get_or_create_for_evento(cls, evento):
        obj, created = cls.objects.get_or_create(
            evento=evento,
            defaults={
                'titulo_evento': evento.title,
                'data_evento': evento.date,
                'horario_evento': evento.time,
            }
        )
        return obj

class RespostaRSVP(models.Model):
    convidado = models.ForeignKey('convidados.Convidado', on_delete=models.CASCADE, related_name='respostas', null=True, blank=True, verbose_name="Convidado")
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='respostas_rsvp', verbose_name="Evento")
    nome_respondente = models.CharField(max_length=255, verbose_name="Nome")
    status = models.CharField(max_length=20, choices=[('CONFIRMADO', 'Confirmado'), ('RECUSADO', 'Não vai')], default='CONFIRMADO', verbose_name="Status")
    num_acompanhantes = models.PositiveIntegerField(default=0, verbose_name="Número de Acompanhantes")
    detalhes_acompanhantes = models.TextField(blank=True, null=True, verbose_name="Detalhes dos Acompanhantes")
    mensagem = models.TextField(blank=True, null=True, verbose_name="Mensagem")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resposta de {self.nome_respondente} ({self.status}) - {self.evento.title}"





