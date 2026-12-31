from django.urls import path
from .views import evento_publico_view, evento_pagina_publica_view, evento_convite_digital_publico_view
from .cart_views import cart_view, cart_add_view, cart_remove_view, cart_info_view, cart_pagamento_view
from .painel_views import (
    casal_login_view, casal_logout_view, casal_dashboard_view, 
    casal_convidados_csv_view, casal_mensagem_acao_view, casal_contribuicao_acao_view,
    casal_site_view, casal_paginas_list_view, casal_pagina_edit_view, casal_paginas_reordenar_view,
    casal_presentes_view, casal_presentes_wizard_view, casal_presentes_toggle_view, casal_presentes_remove_view,
    casal_convidados_view, casal_conta_view, casal_configuracoes_view,
    casal_layout_editor_view, casal_layout_preview_view,
    casal_mensagens_gerenciar_view, casal_mensagem_gerenciar_acao_view,
    casal_convite_digital_view, casal_convite_digital_editor_view
)
from .albuns_views import (
    casal_albuns_view, casal_album_detail_view, casal_album_foto_acao_view, casal_album_remover_view
)
from .enquetes_views import (
    casal_enquetes_view, casal_enquete_detail_view, casal_enquete_acao_view
)
from .endereco_views import casal_endereco_view
from .configuracoes_views import casal_configuracoes_hub_view, casal_configuracoes_sub_view
from .rsvp_views import casal_rsvp_hub_view, casal_rsvp_gerenciar_view, casal_rsvp_export_csv

urlpatterns = [
    path('<slug:slug>/painel/login/', casal_login_view, name='casal_login_view'),
    path('<slug:slug>/painel/logout/', casal_logout_view, name='casal_logout_view'),
    path('<slug:slug>/painel/site/', casal_site_view, name='casal_site_view'),
    path('<slug:slug>/painel/site/paginas/', casal_paginas_list_view, name='casal_paginas_list_view'),
    path('<slug:slug>/painel/site/paginas/reordenar/', casal_paginas_reordenar_view, name='casal_paginas_reordenar_view'),
    path('<slug:slug>/painel/site/paginas/<int:pagina_id>/editar/', casal_pagina_edit_view, name='casal_pagina_edit_view'),
    path('<slug:slug>/painel/site/layout/', casal_layout_editor_view, name='casal_layout_editor_view'),
    path('<slug:slug>/painel/site/layout/preview/', casal_layout_preview_view, name='casal_layout_preview_view'),
    path('<slug:slug>/painel/site/convite/', casal_convite_digital_view, name='casal_convite_digital_view'),
    path('<slug:slug>/painel/site/convite/editor/', casal_convite_digital_editor_view, name='casal_convite_digital_editor_view'),
    path('<slug:slug>/painel/site/albuns/', casal_albuns_view, name='casal_albuns_view'),
    path('<slug:slug>/painel/site/albuns/<int:album_id>/', casal_album_detail_view, name='casal_album_detail_view'),
    path('<slug:slug>/painel/site/albuns/<int:album_id>/remover/', casal_album_remover_view, name='casal_album_remover_view'),
    path('<slug:slug>/painel/site/albuns/<int:album_id>/fotos/<int:foto_id>/acao/', casal_album_foto_acao_view, name='casal_album_foto_acao_view'),
    path('<slug:slug>/painel/site/enquetes/', casal_enquetes_view, name='casal_enquetes_view'),
    path('<slug:slug>/painel/site/enquetes/<int:enquete_id>/', casal_enquete_detail_view, name='casal_enquete_detail_view'),
    path('<slug:slug>/painel/site/enquetes/<int:enquete_id>/acao/', casal_enquete_acao_view, name='casal_enquete_acao_view'),
    path('<slug:slug>/painel/site/endereco/', casal_endereco_view, name='casal_endereco_view'),
    path('<slug:slug>/painel/site/mensagens/', casal_mensagens_gerenciar_view, name='casal_mensagens_gerenciar_view'),
    path('<slug:slug>/painel/site/mensagens/<int:msg_id>/acao/', casal_mensagem_gerenciar_acao_view, name='casal_mensagem_gerenciar_acao_view'),
    path('<slug:slug>/painel/presentes/', casal_presentes_view, name='casal_presentes_view'),
    path('<slug:slug>/painel/presentes/wizard/', casal_presentes_wizard_view, name='casal_presentes_wizard_view'),
    path('<slug:slug>/painel/presentes/<int:presente_id>/toggle/', casal_presentes_toggle_view, name='casal_presentes_toggle_view'),
    path('<slug:slug>/painel/presentes/<int:presente_id>/remove/', casal_presentes_remove_view, name='casal_presentes_remove_view'),
    path('<slug:slug>/painel/convidados/', casal_rsvp_hub_view, name='casal_convidados_view'),
    path('<slug:slug>/painel/convidados/gerenciar/', casal_rsvp_gerenciar_view, name='casal_rsvp_gerenciar_view'),
    path('<slug:slug>/painel/convidados/csv/', casal_rsvp_export_csv, name='casal_convidados_csv_view'),
    path('<slug:slug>/painel/conta/', casal_conta_view, name='casal_conta_view'),
    path('<slug:slug>/painel/configuracoes/', casal_configuracoes_hub_view, name='casal_configuracoes_view'),
    path('<slug:slug>/painel/configuracoes/<str:secao>/', casal_configuracoes_sub_view, name='casal_configuracoes_sub_view'),
    path('<slug:slug>/painel/mensagens/<int:msg_id>/acao/', casal_mensagem_acao_view, name='casal_mensagem_acao_view'),
    path('<slug:slug>/painel/contribuicoes/<int:contrib_id>/acao/', casal_contribuicao_acao_view, name='casal_contribuicao_acao_view'),
    path('<slug:slug>/painel/', casal_dashboard_view, name='casal_dashboard_view'),
    path('<slug:slug>/pagina/<slug:page_slug>/', evento_pagina_publica_view, name='evento_pagina_publica_view'),
    path('<slug:slug>/convite/', evento_convite_digital_publico_view, name='evento_convite_digital_publico_view'),
    path('<slug:slug>/carrinho/', cart_view, name='cart_view'),
    path('<slug:slug>/carrinho/adicionar/', cart_add_view, name='cart_add_view'),
    path('<slug:slug>/carrinho/remover/', cart_remove_view, name='cart_remove_view'),
    path('<slug:slug>/carrinho/informacoes/', cart_info_view, name='cart_info_view'),
    path('<slug:slug>/carrinho/pagamento/', cart_pagamento_view, name='cart_pagamento_view'),
    path('<slug:slug>/', evento_publico_view, name='evento_publico_view'),
]
