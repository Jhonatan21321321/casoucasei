from django.test import TestCase
from datetime import date
from django.contrib.auth.models import User
from eventos.models import Evento, ColaboradorEvento

class ColaboradoresTestCase(TestCase):
    def setUp(self):
        self.user_creator = User.objects.create_user(username="creator", email="creator@example.com", password="password")
        self.user_colab = User.objects.create_user(username="colab", email="colab@example.com", password="password")

        self.evento = Evento.objects.create(
            title="Casamento Ana e Bruno",
            slug="ana-e-bruno",
            couple_names="Ana & Bruno",
            couple_email="creator@example.com",
            date=date(2026, 10, 15)
        )
        self.evento.set_password("senha123")
        ColaboradorEvento.objects.create(evento=self.evento, email="creator@example.com")
        ColaboradorEvento.objects.create(evento=self.evento, email="colab@example.com")

    def test_creator_can_link_and_remove(self):
        self.client.force_login(self.user_creator)
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        # Remover colaborador como creator
        colab = self.evento.colaboradores.get(email="colab@example.com")
        response = self.client.post(f'/{self.evento.slug}/painel/configuracoes/contas/', {
            'action_conta': 'remover',
            'colab_id': colab.id
        })
        self.assertRedirects(response, f'/{self.evento.slug}/painel/configuracoes/contas/')
        self.assertFalse(self.evento.colaboradores.filter(email="colab@example.com").exists())

    def test_collaborator_forbidden_to_link_or_remove(self):
        """Colaborador não pode vincular ou remover contas (retorna 403 Forbidden)."""
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        self.client.force_login(self.user_colab)

        response = self.client.post(f'/{self.evento.slug}/painel/configuracoes/contas/', {
            'action_conta': 'vincular',
            'email': 'outro@example.com'
        })
        self.assertEqual(response.status_code, 403)

    def test_config_contas_get_contains_button_and_modal(self):
        self.client.force_login(self.user_creator)
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.get(f'/{self.evento.slug}/painel/configuracoes/contas/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Vincular conta')
        self.assertContains(response, 'x-show="showVincularModal"')
        self.assertContains(response, 'name="email"')

    def test_creator_can_link_new_account(self):
        self.client.force_login(self.user_creator)
        session = self.client.session
        session[f'evento_painel_{self.evento.id}'] = True
        session.save()

        response = self.client.post(f'/{self.evento.slug}/painel/configuracoes/contas/', {
            'action_conta': 'vincular',
            'email': 'novo.ajudante@example.com'
        })
        self.assertRedirects(response, f'/{self.evento.slug}/painel/configuracoes/contas/')
        self.assertTrue(self.evento.colaboradores.filter(email='novo.ajudante@example.com').exists())
