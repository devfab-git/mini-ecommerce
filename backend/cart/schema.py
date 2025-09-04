import graphene
from graphene_django import DjangoObjectType
from graphql import GraphQLError
from .models import Cart, CartItem
from products.schema import ProductType
from orders.schema import OrderType
from orders.models import Order, OrderItem

# --- TYPES ---
class CartItemType(DjangoObjectType):
    subtotal = graphene.Decimal(description="Totale parziale di questo item (prezzo * quantitÃ )")

    class Meta:
        model = CartItem
        fields = ("id", "product", "quantity", "created_at", "updated_at")

    def resolve_subtotal(self, info):
        return self.get_subtotal()


class CartType(DjangoObjectType):
    calculated_total = graphene.Decimal(description="Totale calcolato del carrello")

    class Meta:
        model = Cart
        fields = ("id", "user", "total_price", "items", "created_at", "updated_at")

    def resolve_calculated_total(self, info):
        return self.calculated_total

# --- QUERIES ---
class Query(graphene.ObjectType):
    cart_by_user = graphene.Field(CartType)

    def resolve_cart_by_user(self, info):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")
        cart, created = Cart.objects.get_or_create(user=user)
        return cart

# --- MUTATIONS ---
class AddToCart(graphene.Mutation):
    cart = graphene.Field(CartType)

    class Arguments:
        product_id = graphene.Int(required=True)
        quantity = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, product_id, quantity):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")

        cart, created = Cart.objects.get_or_create(user=user)
        item, created = CartItem.objects.get_or_create(cart=cart, product_id=product_id)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()
        cart.update_total_price()
        return AddToCart(cart=cart)


class UpdateCartItem(graphene.Mutation):
    cart = graphene.Field(CartType)

    class Arguments:
        product_id = graphene.Int(required=True)
        quantity = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, product_id, quantity):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")

        try:
            cart = Cart.objects.get(user=user)
            item = CartItem.objects.get(cart=cart, product_id=product_id)
        except CartItem.DoesNotExist:
            raise GraphQLError("Prodotto non presente nel carrello")

        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()

        cart.update_total_price()
        return UpdateCartItem(cart=cart)


class RemoveFromCart(graphene.Mutation):
    cart = graphene.Field(CartType)

    class Arguments:
        product_id = graphene.Int(required=True)

    @classmethod
    def mutate(cls, root, info, product_id):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")

        cart = Cart.objects.get(user=user)
        CartItem.objects.filter(cart=cart, product_id=product_id).delete()
        cart.update_total_price()
        return RemoveFromCart(cart=cart)


class ClearCart(graphene.Mutation):
    cart = graphene.Field(CartType)

    @classmethod
    def mutate(cls, root, info):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")

        cart = Cart.objects.get(user=user)
        cart.items.all().delete()
        cart.update_total_price()
        return ClearCart(cart=cart)


class CheckoutCart(graphene.Mutation):
    order = graphene.Field(OrderType)

    @classmethod
    def mutate(cls, root, info):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Utente non autenticato")

        cart = Cart.objects.get(user=user)
        if not cart.items.exists():
            raise GraphQLError("Carrello vuoto")

        # Crea ordine
        order = Order.objects.create(customer=user.customer)
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity
            )
        order.update_total_price()

        # Svuota carrello
        cart.items.all().delete()
        cart.update_total_price()

        return CheckoutCart(order=order)


# --- MUTATIONS GLOBALI ---
class Mutation(graphene.ObjectType):
    add_to_cart = AddToCart.Field()
    update_cart_item = UpdateCartItem.Field()   # nuovo
    remove_from_cart = RemoveFromCart.Field()
    clear_cart = ClearCart.Field()              # nuovo
    checkout_cart = CheckoutCart.Field()
