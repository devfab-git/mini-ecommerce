import graphene
from graphene_django import DjangoObjectType
from .models import Order, OrderItem
from core.models import Customer
from graphql import GraphQLError
from products.models import Product

# Tipi GraphQL
class OrderItemType(DjangoObjectType):
    class Meta:
        model = OrderItem
        fields = "__all__"

class OrderType(DjangoObjectType):
    class Meta:
        model = Order
        fields = "__all__"

class CustomerType(DjangoObjectType):
    class Meta:
        model = Customer
        fields = "__all__"

# Query
class Query(graphene.ObjectType):
    all_orders = graphene.List(OrderType, description="Lista di tutti gli ordini")
    order_by_id = graphene.Field(OrderType, id=graphene.ID(required=True))
    orders_by_customer = graphene.List(OrderType, customer_id=graphene.ID(required=True))

    def resolve_all_orders(root, info):
        user = info.context.user
        if not user.is_authenticated or not user.is_staff:
            raise GraphQLError("Non autorizzato")
        return Order.objects.all()

    def resolve_order_by_id(root, info, id):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Non autorizzato")
        try:
            return Order.objects.get(id=id)
        except Order.DoesNotExist:
            raise GraphQLError("Ordine non trovato")

    def resolve_orders_by_customer(root, info, customer_id):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Non autorizzato")
        return Order.objects.filter(customer_id=customer_id)

# Mutations
class CreateOrder(graphene.Mutation):
    order = graphene.Field(OrderType)

    class Arguments:
        customer_id = graphene.ID(required=True)

    def mutate(self, info, customer_id):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Non autorizzato")
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            raise GraphQLError("Cliente non trovato")
        order = Order.objects.create(customer=customer)
        return CreateOrder(order=order)

class AddOrderItem(graphene.Mutation):
    order_item = graphene.Field(OrderItemType)

    class Arguments:
        order_id = graphene.ID(required=True)
        product_id = graphene.ID(required=True)
        quantity = graphene.Int(required=True)

    def mutate(self, info, order_id, product_id, quantity):
        user = info.context.user
        if not user.is_authenticated:
            raise GraphQLError("Non autorizzato")
        try:
            order = Order.objects.get(id=order_id)
            product = Product.objects.get(id=product_id)
        except (Order.DoesNotExist, Product.DoesNotExist):
            raise GraphQLError("Ordine o prodotto non trovato")
        order_item = OrderItem.objects.create(order=order, product=product, quantity=quantity)
        return AddOrderItem(order_item=order_item)

class Mutation(graphene.ObjectType):
    create_order = CreateOrder.Field()
    add_order_item = AddOrderItem.Field()
