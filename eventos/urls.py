from django.urls import path
from .views import evento_publico_view
from .painel_views import (
    casal_login_view, casal_logout_view, casal_dashboard_view, 
    casal_convidados_csv_view, casal_mensagem_acao_view, casal_contribuicao_acao_view,
    casal_site_view, casal_presentes_view, casal_convidados_view
)

urlpatterns = [
    path('<slug:slug>/painel/login/', casal_login_view, name='casal_login_view'),
    path('<slug:slug>/painel/logout/', casal_logout_view, name='casal_logout_view'),
    path('<slug:slug>/painel/site/', casal_site_view, name='casal_site_view'),
    path('<slug:slug>/painel/presentes/', casal_presentes_view, name='casal_presentes_view'),
    path('<slug:slug>/painel/convidados/', casal_convidados_view, name='casal_convidados_view'),
    path('<slug:slug>/painel/convidados/csv/', casal_convidados_csv_view, name='casal_convidados_csv_view'),
    path('<slug:slug>/painel/mensagens/<int:msg_id>/acao/', casal_mensagem_acao_view, name='casal_mensagem_acao_view'),
    path('<slug:slug>/painel/contribuicoes/<int:contrib_id>/acao/', casal_contribuicao_acao_view, name='casal_contribuicao_acao_view'),
    path('<slug:slug>/painel/', casal_dashboard_view, name='casal_dashboard_view'),
    path('<slug:slug>/', evento_publico_view, name='evento_publico_view'),
]
