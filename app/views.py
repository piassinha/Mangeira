from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import (
    Product, Category, Order, Review, ReturnRequest,
    OrderStatus, UserRole, CartItem, PaymentCard
)
from .serializers import (
    ProductSerializer, OrderSerializer, ReviewSerializer,
    ReturnRequestSerializer, CategorySerializer, CartItemSerializer
)

class ProductListView(generics.ListAPIView):
    queryset = Product.objects.all().prefetch_related("images", "pieces", "category")
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all().prefetch_related("images", "pieces", "category")
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class CartListView(generics.ListAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        order, _ = Order.objects.get_or_create(user=self.request.user, status=OrderStatus.EM_PROCESSAMENTO)
        return CartItem.objects.filter(order=order)

class CartAddItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))
        order, _ = Order.objects.get_or_create(user=request.user, status=OrderStatus.EM_PROCESSAMENTO)
        product = get_object_or_404(Product, pk=product_id)
        cart_item, created = CartItem.objects.get_or_create(order=order, product=product)
        cart_item.quantity += quantity
        cart_item.price = product.price * cart_item.quantity
        cart_item.save()
        return Response({"message": "Item adicionado ao carrinho"}, status=201)

class CartRemoveItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart_item_id = request.data.get("cart_item_id")
        cart_item = get_object_or_404(CartItem, id=cart_item_id, order__user=request.user)
        cart_item.delete()
        return Response({"message": "Item removido do carrinho"}, status=200)

class CartUpdateItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart_item_id = request.data.get("cart_item_id")
        quantity = int(request.data.get("quantity", 1))
        cart_item = get_object_or_404(CartItem, id=cart_item_id, order__user=request.user)
        cart_item.quantity = quantity
        cart_item.price = cart_item.product.price * quantity
        cart_item.save()
        return Response({"message": "Quantidade atualizada"}, status=200)


class OrderCreateView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class UserOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

class UpdateOrderStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        new_status = request.data.get("status")
        role = request.user.role

        if new_status in [
            OrderStatus.PAGAMENTO_APROVADO,
            OrderStatus.PAGAMENTO_REPROVADO,
            OrderStatus.NOTA_FISCAL_EMITIDA,
        ] and role != UserRole.FINANCEIRO:
            return Response({"error": "Somente FINANCEIRO pode alterar para esse status."}, status=403)

        if new_status in [OrderStatus.EM_PREPARACAO, OrderStatus.ENVIADO] and role != UserRole.LOGISTICA:
            return Response({"error": "Somente LOGÍSTICA pode alterar para esse status."}, status=403)

        if new_status in [OrderStatus.RECEBIDO, OrderStatus.SOLICITACAO_DEVOLUCAO] and role != UserRole.CLIENTE:
            return Response({"error": "Somente CLIENTE pode alterar para esse status."}, status=403)

        if new_status in [OrderStatus.EM_DEVOLUCAO, OrderStatus.DEVOLVIDO, OrderStatus.DEVOLUCAO_CANCELADA] and role != UserRole.POS_VENDA:
            return Response({"error": "Somente PÓS-VENDA pode alterar para esse status."}, status=403)

        order.status = new_status
        order.save()
        return Response({"message": f"Status do pedido atualizado para {new_status}"}, status=200)

class AddPaymentCardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        if order.payment_method != "CARTAO":
            return Response({"error": "Método de pagamento não é cartão"}, status=400)
        data = request.data
        PaymentCard.objects.update_or_create(
            order=order,
            defaults={
                "number": data["number"],
                "expiration": data["expiration"],
                "holder_name": data["holder_name"],
                "cvv": data["cvv"]
            }
        )
        return Response({"message": "Cartão registrado com sucesso"}, status=201)


class ReviewCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_item_id = request.data.get("order_item")
        rating = int(request.data.get("rating", 0))
        comment = request.data.get("comment", "")

        if not (1 <= rating <= 5):
            return Response({"error": "A nota deve ser entre 1 e 5."}, status=400)

        order_item = get_object_or_404(CartItem, id=order_item_id)

        if order_item.order.user != request.user:
            return Response({"error": "Você não pode avaliar itens de outro usuário."}, status=403)

        review = Review.objects.create(
            order_item=order_item,
            user=request.user,
            product=order_item.product,
            rating=rating,
            comment=comment,
        )

        product = order_item.product
        reviews = product.reviews.all()
        product.rating_count = reviews.count()
        product.avg_rating = sum(r.rating for r in reviews) / product.rating_count
        product.save()

        return Response(ReviewSerializer(review).data, status=201)

class ProductReviewListView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        product_id = self.kwargs['pk']
        return Review.objects.filter(product__id=product_id)


class ReturnRequestCreateView(generics.CreateAPIView):
    queryset = ReturnRequest.objects.all()
    serializer_class = ReturnRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        order = serializer.validated_data["order"]
        if order.user != self.request.user:
            raise PermissionError("Você não pode solicitar devolução de pedidos de outro usuário.")
        serializer.save()

class ReturnRequestUpdateStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        return_request = get_object_or_404(ReturnRequest, pk=pk)
        new_status = request.data.get("status")
        if request.user.role != UserRole.POS_VENDA:
            return Response({"error": "Somente PÓS-VENDA pode alterar status de devolução."}, status=403)
        
        return Response({"message": f"Status da devolução atualizado para {new_status}"}, status=200)
