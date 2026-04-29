from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from TiendaOnline.models import Product, Category

# Crear grupo Administrador
def crear_grupos_y_permisos():
    admin_group, _ = Group.objects.get_or_create(name='Administrador')

    # Permisos completos para el grupo Administrador
    product_ct = ContentType.objects.get_for_model(Product)
    category_ct = ContentType.objects.get_for_model(Category)
    permisos_admin = Permission.objects.filter(content_type__in=[product_ct, category_ct])
    admin_group.permissions.set(permisos_admin)

    #Crear grupo Cliente (sin permisos especiales)
    Group.objects.get_or_create(name='Cliente')

    #Crear grupo Bodega
    bodega_group, _ = Group.objects.get_or_create(name='Bodega')

    #Permisos limitados para el grupo Bodega (ver y modificar productos)
    permisos_bodega = Permission.objects.filter(
        content_type=product_ct,
        codename__in=['view_product', 'change_product']
    )
    bodega_group.permissions.set(permisos_bodega)

    print("✅ Grupos y permisos creados o actualizados.")
