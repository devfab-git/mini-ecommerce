from django.db import models
from core.models import CustomUser
from products.models import Product
from core.models import TimestampModel


class Wishlist(TimestampModel):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='wishlist')
    products = models.ManyToManyField(Product, related_name='wishlisted_by', blank=True)

    def __str__(self):
        return f"Wishlist di {self.user.email}"
