from django.db import models
from django.db.models import Sum, F
from core.models import CustomUser, TimestampModel
from products.models import Product


class Cart(TimestampModel):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="cart"
    )
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def update_total_price(self):
        """
        Ricalcola il totale del carrello dai CartItems.
        """
        total = self.items.aggregate(
            total=Sum(F("quantity") * F("product__price"))
        )["total"] or 0
        self.total_price = total
        self.save(update_fields=["total_price"])

    @property
    def calculated_total(self):
        """
        Totale calcolato senza salvarlo.
        """
        return self.items.aggregate(
            total=Sum(F("quantity") * F("product__price"))
        )["total"] or 0

    def __str__(self):
        return f"Carrello di {self.user.email}"


class CartItem(TimestampModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)

    def get_subtotal(self):
        return (self.product.price if self.product else 0) * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name if self.product else 'Prodotto eliminato'}"
