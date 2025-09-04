from django.db import models
from django.db.models import Sum, F
from core.models import CustomUser, TimestampModel
from products.models import Product


class Order(TimestampModel):
    STATUS_CHOICES = [
        ('PENDING', 'In attesa'),
        ('SHIPPED', 'Spedito'),
        ('DELIVERED', 'Consegnato'),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    # Prezzo totale persistente
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def update_total_price(self):
        """
        Aggiorna il prezzo totale dell' ordine calcolandolo dagli items.
        Utile da richiamare quando si modificano quantita' /prodotti.
        """
        total = self.items.aggregate(
            total=Sum(F("quantity") * F("product__price"))
        )["total"] or 0
        self.total_price = total
        self.save(update_fields=["total_price"])

    @property
    def calculated_total(self):
        """
        Calcolo dinamico, senza salvare nel DB.
        """
        return self.items.aggregate(
            total=Sum(F("quantity") * F("product__price"))
        )["total"] or 0

    def __str__(self):
        return f"Ordine #{self.id} - {self.user.email if self.user else 'N/A'}"


class OrderItem(TimestampModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name if self.product else 'Prodotto eliminato'}"

    def get_subtotal(self):
        return (self.product.price if self.product else 0) * self.quantity
