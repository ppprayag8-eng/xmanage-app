# xapp/urls.py

from django.urls import path
from . import views

app_name = 'xapp'

urlpatterns = [

    # ==================== ITEM MASTER URLS ====================
    path('items/', views.item_list, name='item_list'),
    path('items/create/', views.item_create, name='item_create'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/<int:pk>/update/', views.item_update, name='item_update'),
    path('items/<int:pk>/delete/', views.item_delete, name='item_delete'),

    # ==================== GOODS IN URLS ====================
    path('goods-in/', views.goods_in_list, name='goods_in_list'),
    path('goods-in/create/', views.goods_in_create, name='goods_in_create'),
    path('goods-in/<int:pk>/', views.goods_in_detail, name='goods_in_detail'),
    path('goods-in/<int:pk>/update/', views.goods_in_update, name='goods_in_update'),
    path('goods-in/<int:pk>/delete/', views.goods_in_delete, name='goods_in_delete'),

    # ==================== GOODS OUT URLS ====================
    path('goods-out/', views.goods_out_list, name='goods_out_list'),
    path('goods-out/create/', views.goods_out_create, name='goods_out_create'),
    path('goods-out/<int:pk>/', views.goods_out_detail, name='goods_out_detail'),
    path('goods-out/<int:pk>/update/', views.goods_out_update, name='goods_out_update'),
    path('goods-out/<int:pk>/delete/', views.goods_out_delete, name='goods_out_delete'),

    # ==================== STOCK REPORT ====================
    path('stock-report/', views.stock_report, name='stock_report'),
    path('load-test-data/', views.load_synthetic_data, name='load_synthetic_data'),

]