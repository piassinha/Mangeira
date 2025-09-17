from django.db import models
from django.contrib.auth.models import AbstractUser



class UserRole(models.TextChoices):
    CLIENTE = "CLIENTE", "Cliente"
    FINANCEIRO = "FINANCEIRO", "Financeiro"
    LOGISTICA = "LOGISTICA", "Logística"
    POS_VENDA = "POS_VENDA", "Pós-venda"


class User(AbstractUser):
    cpf = models.CharField(max_length=14, unique=True)
    address = models.TextField()
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CLIENTE,
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name



class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    installment_max = models.IntegerField(default=1)
    avg_rating = models.FloatField(default=0.0)
    rating_count = models.IntegerField(default=0)

    def __str__(self):
        return self.name



class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")

    def __str__(self):
        return f"Imagem de {self.product.name}"


class Piece(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="pieces")
    name = models.CharField(max_length=100)
    dimensions = models.CharField(max_length=100) 
    weight = models.DecimalField(max_digits=6, decimal_places=2) 

    def __str__(self):
        return f"{self.name} - {self.product.name}"



class OrderStatus(models.TextChoices):
    EM_PROCESSAMENTO = "EM_PROCESSAMENTO", "Em Processamento"
    PAGAMENTO_APROVADO = "PAGAMENTO_APROVADO", "Pagamento Aprovado"
    PAGAMENTO_REPROVADO = "PAGAMENTO_REPROVADO", "Pagamento Reprovado"
    NOTA_FISCAL_EMITIDA = "NOTA_FISCAL_EMITIDA", "Nota Fiscal Emitida"
    EM_PREPARACAO = "EM_PREPARACAO", "Em Preparação"
    ENVIADO = "ENVIADO", "Enviado"
    RECEBIDO = "RECEBIDO", "Recebido"
    SOLICITACAO_DEVOLUCAO = "SOLICITACAO_DEVOLUCAO", "Solicitação de Devolução"
    EM_DEVOLUCAO = "EM_DEVOLUCAO", "Em Devolução"
    DEVOLVIDO = "DEVOLVIDO", "Devolvido"
    DEVOLUCAO_CANCELADA = "DEVOLUCAO_CANCELADA", "Devolução Cancelada"
    CANCELADO = "CANCELADO", "Cancelado"


class Order(models.Model):
    PAYMENT_METHODS = [
        ("PIX", "PIX"),
        ("BOLETO", "Boleto"),
        ("CARTAO", "Cartão de Crédito"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(
        max_length=50,
        choices=OrderStatus.choices,
        default=OrderStatus.EM_PROCESSAMENTO,
    )
    tracking_code = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido {self.id} - {self.user.username}"



class CartItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"



class PaymentCard(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="card")
    number = models.CharField(max_length=16)
    expiration = models.CharField(max_length=5)  
    holder_name = models.CharField(max_length=100)
    cvv = models.CharField(max_length=4)

    def __str__(self):
        return f"Cartão {self.holder_name} - Pedido {self.order.id}"


class Review(models.Model):
    order_item = models.ForeignKey(CartItem, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    rating = models.IntegerField()  
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Avaliação {self.rating} - {self.product.name}"



class ReturnRequest(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="returns")
    item = models.ForeignKey(CartItem, on_delete=models.CASCADE)
    reason = models.TextField()
    requested_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Devolução Pedido {self.order.id} - Item {self.item.id}"
