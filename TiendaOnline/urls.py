from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='index'),
    path('', views.product_list, name='product_list'),
    path('producto/<int:product_id>/', views.product_detail, name='product_detail'),

    path('carrito/', views.cart_view, name='cart_view'),
    path('carrito/update/<int:cart_item_id>/<str:action>/', views.update_cart_item, name='update_cart_item'),
    path('carrito/remove/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),


    path('agregar/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('register/', views.register, name='register'),
    path('categorias/', views.categorias, name='categorias'),
    path('productos/', views.productos, name='productos'),
    
    path('management/', views.gestion_home, name='gestion_home'),
    
    # Gestión de productos
    path('management/products/', views.manage_products, name='manage_products'),
    path('management/products/add/', views.add_product, name='add_product'),
    path('management/products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('management/products/delete/<int:pk>/', views.delete_product, name='delete_product'),

    # Gestión de categorías
    path('management/categories/', views.manage_categories, name='manage_categories'),
    path('management/categories/add/', views.add_category, name='add_category'),
    path('management/categories/edit/<int:pk>/', views.edit_category, name='edit_category'),
    path('management/categories/delete/<int:pk>/', views.delete_category, name='delete_category'),
    path('categorias/<slug:slug>/', views.products_by_category, name='products_by_category'),

    path('manage-user-roles/', views.manage_user_roles, name='manage_user_roles'),
    path('get-user-roles/<int:user_id>/', views.get_user_roles, name='get_user_roles'),

    path('bodega/stock/', views.manage_stock, name='manage_stock'),
    path('bodega/stock/update/<int:product_id>/', views.update_stock, name='update_stock'),

    path('buscar/', views.search_product, name='search_product'),



]
