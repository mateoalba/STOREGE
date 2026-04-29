from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from .models import Product, Category, CartItem, Order, OrderItem, ProductImage
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .forms import CategoryForm, ProductForm, ProductImageForm
from django.urls import reverse
from django.contrib import messages
from django.db import transaction
from .forms import BootstrapAuthenticationForm
from django.contrib.auth.views import LoginView
from .forms import BootstrapUserCreationForm
from .forms import CheckoutForm, UserGroupForm
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Prefetch
from datetime import datetime
import random




# Vista principal de gestión
@login_required
def gestion_home(request):
    return render(request, 'TiendaOnline/gestion_home.html')


@login_required
def manage_categories(request):
    categories = Category.objects.all()
    return render(request, 'TiendaOnline/manage_categories.html', {'categories': categories})

@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES) 
        if form.is_valid():
            form.save()
            return redirect('manage_categories')
    else:
        form = CategoryForm()
    return render(request, 'TiendaOnline/add_category.html', {'form': form})

# Vista para editar una categoría
@login_required
def edit_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category) 
        if form.is_valid():
            form.save()
            return redirect('manage_categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'TiendaOnline/edit_category.html', {'form': form})

# Vista para eliminar una categoría
@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        return redirect('manage_categories')
    return render(request, 'TiendaOnline/delete_category.html', {'category': category})

#Para mostrar las categorias en la pestaña de categorias
def categorias(request):
    categories = list(Category.objects.all())
    group_size = 5
    grouped_categories = [categories[i:i + group_size] for i in range(0, len(categories), group_size)]

    all_products = list(Product.objects.all())
    random_products = random.sample(all_products, min(len(all_products), 9))

    return render(request, 'TiendaOnline/categorias.html', {
        'grouped_categories': grouped_categories,
        'random_products': random_products,
    })



# Vista para gestionar productos
@login_required
def manage_products(request):
    products = Product.objects.all()  # Obtener todos los productos
    return render(request, 'TiendaOnline/manage_products.html', {'products': products})

#Filtrar productos por categoria
def products_by_category(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    return render(request, 'TiendaOnline/products_by_category.html', {
        'category': category,
        'products': products
    })

# Vista para agregar un nuevo producto
@login_required
@permission_required('TiendaOnline.add_product', raise_exception=True)
def add_product(request):
    if request.method == 'POST':
        product_form = ProductForm(request.POST)

        if product_form.is_valid():
            product = product_form.save()

            # Obtener todas las imágenes desde el input múltiple
            images = request.FILES.getlist('images')
            for img in images:
                ProductImage.objects.create(product=product, image=img)

            return redirect('manage_products')  # Ajusta según tu ruta

    else:
        product_form = ProductForm()

    return render(request, 'TiendaOnline/add_product.html', {
        'product_form': product_form,
    })

# Vista para editar un producto existente
@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('manage_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'TiendaOnline/edit_product.html', {'form': form})

# Vista para eliminar un producto
@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()  # Eliminar el producto
        return redirect('manage_products')
    return render(request, 'TiendaOnline/delete_product.html', {'product': product})

#Para que los productos aparescan en la pestaña productos 
def productos(request):
    products = Product.objects.all()
    return render(request, 'TiendaOnline/productos.html', {'products': products})

# Vista para la página de inicio
def index(request):
    products = Product.objects.all()

    # Productos con imágenes para el carrusel principal
    products_with_images = Product.objects.prefetch_related(
        Prefetch('images', queryset=ProductImage.objects.all())
    ).filter(images__isnull=False).distinct()

    # Obtener preferencias guardadas en sesión, o poner valores por defecto
    language = request.session.get('language', 'es')
    currency = request.session.get('currency', 'USD')
    country = request.session.get('country', 'US')

    return render(request, 'TiendaOnline/index.html', {
        'products': products,
        'products_with_images': products_with_images,
        'is_index': True,
        'language': language,
        'currency': currency,
        'country': country,
        'current_year': datetime.now().year,  # Por si quieres mostrarlo en footer
    })

# Mostrar lista de productos
def product_list(request):
    products = Product.objects.all().prefetch_related('images')
    return render(request, 'product_list.html', {'products': products})

# Detalle de producto
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    previous_url = request.META.get('HTTP_REFERER')  # URL de la página anterior (si existe)
    return render(request, 'product_detail.html', {
        'product': product,
        'previous_url': previous_url,
    })

# Agregar producto al carrito
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)

    if not created:
        cart_item.quantity += 1
    cart_item.save()
    # Agregar un mensaje flash
    messages.success(request, f'¡El producto "{product.name}" ha sido agregado al carrito!')

    # Guardamos en sesión la página anterior (solo si existe)
    referer = request.META.get('HTTP_REFERER')
    if referer:
        request.session['last_visited'] = referer
        return redirect(referer)  # Regresa a la página anterior
    return redirect('productos') 

# Ver el carrito
@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.product.price * item.quantity for item in cart_items)
    last_visited = request.session.get('last_visited', reverse('productos'))
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total,
        'last_visited': last_visited
    })

# Finalizar compra
@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)

    if not cart_items:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Verificar stock
                    for item in cart_items:
                        if item.quantity > item.product.stock:
                            messages.error(request, f"No hay suficiente stock para '{item.product.name}'.")
                            return redirect('cart_view')

                    # Crear orden con los datos válidos del formulario
                    order = Order.objects.create(
                        user=request.user,
                        telefono=form.cleaned_data['telefono'],
                        cedula=form.cleaned_data['cedula'],
                        direccion=form.cleaned_data['direccion'],
                    )

                    # Crear items de la orden y actualizar stock
                    for item in cart_items:
                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            quantity=item.quantity
                        )
                        item.product.stock -= item.quantity
                        item.product.save()

                    total = sum(item.product.price * item.quantity for item in cart_items)
                    cart_items.delete()

                    messages.success(request, "¡Compra realizada con éxito!")
                    return render(request, 'nota_venta.html', {'order': order, 'total': total})

            except Exception as e:
                messages.error(request, f"Ocurrió un error durante el checkout: {str(e)}")
                return redirect('cart_view')
    else:
        form = CheckoutForm()

    return render(request, 'checkout_form.html', {'form': form})


@login_required
def update_cart_item(request, cart_item_id, action):
    cart_item = get_object_or_404(CartItem, id=cart_item_id, user=request.user)

    if action == 'increase':
        cart_item.quantity += 1
        messages.success(request, f'Cantidad de {cart_item.product.name} aumentada.')
    elif action == 'decrease' and cart_item.quantity > 1:
        cart_item.quantity -= 1
        messages.success(request, f'Cantidad de {cart_item.product.name} reducida.')
    else:
        messages.error(request, 'No se puede reducir la cantidad a menos de 1.')

    cart_item.save()

    return redirect('cart_view')

#Eliminar productos del carrito 
@login_required
def remove_from_cart(request, cart_item_id):
    cart_item = get_object_or_404(CartItem, id=cart_item_id, user=request.user)
    cart_item.delete()
    messages.success(request, f'{cart_item.product.name} ha sido eliminado del carrito.')
    return redirect('cart_view')



@login_required
def order_summary(request, order_id):
    # Obtenemos el pedido usando el ID
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Verificamos si el pedido tiene productos
    if not order.items.exists():
        return redirect('product_list')  # Si no hay productos, redirigir a la tienda

    # Renderizamos la plantilla de confirmación
    return render(request, 'order_summary.html', {'order': order})



def register(request):
    if request.method == 'POST':
        form = BootstrapUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # o redirige a donde quieras
    else:
        form = BootstrapUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

class CustomLoginView(LoginView):
    authentication_form = BootstrapAuthenticationForm


@login_required
@permission_required('auth.change_user', raise_exception=True)  # Solo admins pueden cambiar usuarios
def manage_user_roles(request):
    if request.method == 'POST':
        form = UserGroupForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            groups = form.cleaned_data['groups']

            # Asignar grupos al usuario
            user.groups.set(groups)
            user.save()

            messages.success(request, f"Roles actualizados para el usuario {user.username}.")
            return redirect('manage_user_roles')
    else:
        form = UserGroupForm()

    return render(request, 'TiendaOnline/manage_user_roles.html', {'form': form})


@login_required
def get_user_roles(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        groups = list(user.groups.values_list('name', flat=True))
        return JsonResponse({'groups': groups})
    except User.DoesNotExist:
        return JsonResponse({'groups': []})

#Gestion de stock y bodega
    
def is_bodega(user):
    return user.groups.filter(name='Bodega').exists()

@login_required
@user_passes_test(is_bodega)
def manage_stock(request):
    products = Product.objects.all()
    return render(request, 'TiendaOnline/manage_stock.html', {'products': products})

@require_POST
@login_required
@user_passes_test(is_bodega)
def update_stock(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        action = request.POST.get('action')

        if action == 'add':
            product.stock += quantity
        elif action == 'remove':
            product.stock = max(0, product.stock - quantity)

        product.save()
    except (Product.DoesNotExist, ValueError):
        messages.error(request, "Producto no válido o cantidad incorrecta.")

    return redirect('manage_stock')


def search_product(request):
    query = request.GET.get('q', '').strip()
    
    if query:
        products = Product.objects.filter(name__icontains=query)
        
        if products.count() == 1:
            return redirect('product_detail', product_id=products.first().pk)
        
        elif products.exists():
            return render(request, 'product_list.html', {'products': products, 'query': query})
        
        else:
            return render(request, 'productos/producto_no_encontrado.html', {'query': query})
    
    # Si no hay query, puedes mostrar todos o un mensaje
    return render(request, 'productos/producto_no_encontrado.html')
    
