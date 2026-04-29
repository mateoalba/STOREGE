from django import forms
from .models import Category, Product, ProductImage
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from django.forms import modelformset_factory

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'banner']  # Agregamos descripcion y banner
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'banner': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

# Formulario para gestionar productos
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'category']


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image']

# Formset para manejar varias imágenes a la vez
ProductImageFormSet = modelformset_factory(
    ProductImage,
    form=ProductImageForm,
    extra=3,  # cantidad de imágenes nuevas que puedes agregar en el form
    can_delete=True  # permite eliminar imágenes existentes
)


class BootstrapAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class BootstrapUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class CheckoutForm(forms.Form):
    telefono = forms.CharField(
        label="Teléfono",
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': '+57 300 1234567'
        })
    )
    cedula = forms.CharField(
        label="Cédula",
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': '1234567890'
        })
    )
    direccion = forms.CharField(
        label="Dirección",
        widget=forms.Textarea(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'rows': 3,
            'placeholder': 'Dirección de envío completa'
        })
    )

    # Datos de la tarjeta
    nombre_tarjeta = forms.CharField(
        label="Nombre en la tarjeta",
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': 'Nombre que aparece en la tarjeta'
        })
    )
    numero_tarjeta = forms.CharField(
        label="Número de tarjeta",
        max_length=19,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': 'Número de tarjeta (16 dígitos)'
        })
    )
    fecha_expiracion = forms.CharField(
        label="Fecha de expiración",
        max_length=5,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': 'MM/AA'
        })
    )
    cvv = forms.CharField(
        label="CVV",
        max_length=4,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg shadow-sm rounded-3',
            'placeholder': 'Código CVV'
        })
    )

class UserGroupForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Usuario",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'user-select'})
    )
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        label="Grupos (Roles)",
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'group-checkbox'})
    )