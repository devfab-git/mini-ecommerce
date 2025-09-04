""""
import graphene
from graphene_django import DjangoObjectType
from core.models import CustomUser
import graphql_jwt


# --- TYPES ---
class UserType(DjangoObjectType):
    class Meta:
        model = CustomUser
        fields = ("id", "email", "first_name", "last_name")


# --- QUERIES ---
class Query(graphene.ObjectType):
    me = graphene.Field(UserType)
    users = graphene.List(UserType)

    def resolve_me(self, info):
        user = info.context.user
        if user.is_authenticated:
            return user
        return None

    def resolve_users(self, info):
        return CustomUser.objects.all()


# --- MUTATIONS ---
class Mutation(graphene.ObjectType):
    # JWT mutations
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token = graphql_jwt.Verify.Field()
    refresh_token = graphql_jwt.Refresh.Field()


# --- SCHEMA ---
schema = graphene.Schema(query=Query, mutation=Mutation)
"""

import graphene
from graphene_django import DjangoObjectType
from core.models import CustomUser
import graphql_jwt

# importa gli schema delle altre app
from products.schema import Query as ProductQuery, Mutation as ProductMutation
from orders.schema import Query as OrderQuery, Mutation as OrderMutation
from cart.schema import Query as CartQuery, Mutation as CartMutation


# --- TYPES ---
class UserType(DjangoObjectType):
    class Meta:
        model = CustomUser
        fields = ("id", "email", "first_name", "last_name")


# --- QUERIES ---
class Query(ProductQuery, OrderQuery, CartQuery, graphene.ObjectType):
    me = graphene.Field(UserType)
    users = graphene.List(UserType)

    def resolve_me(self, info):
        user = info.context.user
        if user.is_authenticated:
            return user
        return None

    def resolve_users(self, info):
        return CustomUser.objects.all()


# --- MUTATIONS ---
class Mutation(ProductMutation, OrderMutation, CartMutation, graphene.ObjectType):
    # JWT mutations
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token = graphql_jwt.Verify.Field()
    refresh_token = graphql_jwt.Refresh.Field()


# --- SCHEMA ---
schema = graphene.Schema(query=Query, mutation=Mutation)