from django.db import models
from django.contrib.auth.models import User
from PIL import Image
from django.utils.text import slugify
from django.utils import timezone
from django.core.exceptions import ValidationError

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    banner = models.ImageField(upload_to='category_banners/', blank=True, null=True)  # Nuevo campo

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE)  # Relación con Category

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Guarda primero para tener la imagen en el disco

        img = Image.open(self.image.path)
        # Redimensionar solo si la imagen es más grande que el tamaño deseado
        max_size = (800, 1200)
        if img.height > max_size[1] or img.width > max_size[0]:
            img.thumbnail(max_size)
            img.save(self.image.path)

    def __str__(self):
        return f"Imagen de {self.product.name}"

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def clean(self):
        """ Aseguramos que la cantidad no sea 0 o negativa """
        if self.quantity <= 0:
            raise ValidationError('La cantidad debe ser al menos 1.')

    def subtotal(self):
        return self.product.price * self.quantity

    def save(self, *args, **kwargs):
        self.clean()  # Llamamos al método de validación antes de guardar
        super().save(*args, **kwargs)


class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendiente'),
        ('PAID', 'Pagado'),
        ('SHIPPED', 'Enviado'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')

    # Campos que debes agregar
    telefono = models.CharField(max_length=20, blank=True)
    cedula = models.CharField(max_length=20, blank=True)
    direccion = models.TextField(blank=True)

    def total(self):
        return sum(item.subtotal() for item in self.items.all())

    def __str__(self):
        return f"Orden #{self.id} - {self.user.username}"
    

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    def subtotal(self):
        return self.product.price * self.quantity


