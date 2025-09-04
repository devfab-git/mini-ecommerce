import graphene
from graphene_django import DjangoObjectType
from graphql import GraphQLError
from .models import Product, Category

# --- TYPES ---
class CategoryType(DjangoObjectType):
    class Meta:
        model = Category
        fields = ("id", "name")


class ProductType(DjangoObjectType):
    class Meta:
        model = Product
        fields = "__all__"

# --- QUERIES ---
class Query(graphene.ObjectType):
    all_products = graphene.List(ProductType, description="Lista di tutti i prodotti")
    product_by_id = graphene.Field(ProductType, id=graphene.ID(required=True), description="Recupera un prodotto tramite ID")
    products_in_stock = graphene.List(ProductType, description="Prodotti disponibili con stock maggiore di zero")
    all_categories = graphene.List(CategoryType, description="Lista di tutte le categorie")

    # Resolver
    def resolve_all_products(root, info):
        return Product.objects.all()

    def resolve_product_by_id(root, info, id):
        try:
            return Product.objects.get(id=id)
        except Product.DoesNotExist:
            raise GraphQLError(f"Prodotto con ID {id} non trovato")

    def resolve_products_in_stock(root, info):
        return Product.objects.filter(stock__gt=0)

    def resolve_all_categories(root, info):
        return Category.objects.all()

# --- MUTATIONS ---
class CreateProduct(graphene.Mutation):
    product = graphene.Field(ProductType)

    class Arguments:
        name = graphene.String(required=True)
        category_id = graphene.ID()
        price = graphene.Float(required=True)
        description = graphene.String()
        stock = graphene.Int(required=True)

    def mutate(self, info, name, price, stock, description="", category_id=None):
        user = info.context.user
        if not user.is_authenticated or not user.is_staff:
            raise GraphQLError("Non autorizzato")

        category = None
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise GraphQLError("Categoria non trovata")

        product = Product(name=name, price=price, description=description, stock=stock, category=category)
        product.save()
        return CreateProduct(product=product)


class UpdateProduct(graphene.Mutation):
    product = graphene.Field(ProductType)

    class Arguments:
        id = graphene.ID(required=True)
        name = graphene.String()
        price = graphene.Float()
        description = graphene.String()
        stock = graphene.Int()
        category_id = graphene.ID()

    def mutate(self, info, id, **kwargs):
        user = info.context.user
        if not user.is_authenticated or not user.is_staff:
            raise GraphQLError("Non autorizzato")
        try:
            product = Product.objects.get(id=id)
        except Product.DoesNotExist:
            raise GraphQLError("Prodotto non trovato")

        # Aggiorna categoria se fornita
        category_id = kwargs.pop("category_id", None)
        if category_id:
            try:
                product.category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise GraphQLError("Categoria non trovata")

        for key, value in kwargs.items():
            setattr(product, key, value)
        product.save()
        return UpdateProduct(product=product)


class DeleteProduct(graphene.Mutation):
    success = graphene.Boolean()

    class Arguments:
        id = graphene.ID(required=True)

    def mutate(self, info, id):
        user = info.context.user
        if not user.is_authenticated or not user.is_staff:
            raise GraphQLError("Non autorizzato")
        try:
            product = Product.objects.get(id=id)
            product.delete()
            return DeleteProduct(success=True)
        except Product.DoesNotExist:
            raise GraphQLError("Prodotto non trovato")


# --- MUTATIONS PRINCIPALI ---
class Mutation(graphene.ObjectType):
    create_product = CreateProduct.Field()
    update_product = UpdateProduct.Field()
    delete_product = DeleteProduct.Field()