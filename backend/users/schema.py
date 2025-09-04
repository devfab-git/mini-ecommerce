import graphene
from graphene_django import DjangoObjectType
from .models import CustomUser, Wishlist

class CustomUserType(DjangoObjectType):
    class Meta:
        model = CustomUser
        fields = "__all__"

class WishlistType(DjangoObjectType):
    class Meta:
        model = Wishlist
        fields = "__all__"

class Query(graphene.ObjectType):
    all_users = graphene.List(CustomUserType)
    all_wishlists = graphene.List(WishlistType)

    def resolve_all_users(root, info):
        return CustomUser.objects.all()

    def resolve_all_wishlists(root, info):
        return Wishlist.objects.all()

class Mutation(graphene.ObjectType):
    pass  # mutation per utenti e wishlist verranno aggiunte dopo
