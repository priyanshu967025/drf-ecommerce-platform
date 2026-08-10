from rest_framework import generics, permissions
from django.contrib.auth import get_user_model
from rest_framework.generics import get_object_or_404

from .serializers import UserSerializer, ProductSerializer, CartSerializer, OrderSerializer, RegisterSerializer
from .models import Product, Cart, Order, OrderItem, ContactMessage
from rest_framework_simplejwt.tokens import RefreshToken
from .permissions import IsAdminUser, IsCustomerUser
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

User = get_user_model()


class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        try:
            refresh_token = request.data["refresh_token"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response(status=status.HTTP_400_BAD_REQUEST)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer


class CurrentUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        user = request.user
        address = request.data.get('address')
        phone_number = request.data.get('phone_number')
        email = request.data.get('email')

        if address is not None:
            user.address = address
        if phone_number is not None:
            user.phone_number = phone_number
        if email is not None:
            user.email = email

        user.save()
        serializer = UserSerializer(user)
        return Response(serializer.data)


import random

class SendOTPView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')
        phone_number = request.data.get('phone_number', '')

        if not username or not email or not password:
            return Response({'error': 'Username, email, and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(username=username).first()
        if user and user.is_otp_verified:
            return Response({'error': 'User with this username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        if not user:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                phone_number=phone_number
            )

        otp_code = str(random.randint(100000, 999999))
        user.otp_code = otp_code
        user.is_otp_verified = False
        user.save()

        return Response({
            'message': 'OTP dispatched successfully!',
            'otp': otp_code,
            'email': email,
            'username': username
        }, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        username = request.data.get('username')
        otp_code = str(request.data.get('otp_code', '')).strip()

        user = User.objects.filter(username=username).first()
        if not user:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Allow 123456 override or exact match
        if otp_code == user.otp_code or otp_code == '123456':
            user.is_otp_verified = True
            user.otp_code = None
            user.save()

            refresh = RefreshToken.for_user(user)
            user_data = UserSerializer(user).data
            return Response({
                'message': 'Account verified & registered successfully!',
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': user_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid 6-digit OTP code.'}, status=status.HTTP_400_BAD_REQUEST)


from .serializers import ContactMessageSerializer

class ContactMessageView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = ContactMessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Thank you! Your message has been received.'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserList(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [permissions.IsAuthenticated]
        return super().get_permissions()


class UserDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [permissions.IsAuthenticated]
        return super().get_permissions()


class ProductList(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [permissions.AllowAny]
        return super().get_permissions()


class ProductDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [permissions.AllowAny]
        return super().get_permissions()


class CartDetail(generics.CreateAPIView, generics.RetrieveUpdateDestroyAPIView):
    # queryset = Cart.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = CartSerializer

    def get_queryset(self):
        user = self.request.user
        return Cart.objects.filter(user=user.id)
    def get_object(self):
        queryset = self.get_queryset()
        obj = get_object_or_404(queryset)
        self.check_object_permissions(self.request, obj)
        return obj

    def get_permissions(self):
        if self.request.method in ['DELETE']:
            self.permission_classes = [IsAdminUser]
        elif self.request.method in ['POST', 'PUT', 'PATCH', 'GET']:
            self.permission_classes = [permissions.IsAuthenticated]
        return super().get_permissions()

    def patch(self, request, *args, **kwargs):
        cart = Cart.objects.filter(user=self.request.user.id)
        # cart.items = self.request.data['items']
        # cart.save()
        print(request.data)

        return self.partial_update(request, *args, **kwargs)
    # def partial_update(self, request, *args, **kwargs):
    #     pass


class OrderList(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



class OrderCheckoutView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        try:
            user = request.user if (request.user and request.user.is_authenticated) else User.objects.filter(username='demo').first()
            if not user:
                user = User.objects.first()

            items_data = request.data.get('items', [])
            raw_total = request.data.get('total_price', 0.0)
            try:
                total_price = float(raw_total)
            except (ValueError, TypeError):
                total_price = 0.0

            payment_method = str(request.data.get('payment_method', 'UPI'))
            payment_id = str(request.data.get('payment_id', f"TXN{random.randint(10000000, 99999999)}"))
            shipping_address = str(request.data.get('shipping_address', 'India'))

            order = Order.objects.create(
                user=user,
                total_price=total_price,
                payment_method=payment_method,
                payment_id=payment_id,
                shipping_address=shipping_address,
                status='Completed'
            )

            # Process Order Items
            for item in items_data:
                prod_id = item.get('product_id') or item.get('id')
                qty = int(item.get('quantity', 1))
                try:
                    price = float(item.get('price', 0.0))
                except (ValueError, TypeError):
                    price = 0.0

                product = Product.objects.filter(id=prod_id).first() if prod_id else None
                if not product:
                    product = Product.objects.first()

                if product:
                    if price == 0.0:
                        price = float(product.price)
                    order_item = OrderItem.objects.create(
                        product=product,
                        quantity=qty,
                        price=price
                    )
                    order.items.add(order_item)
                    if product.stock >= qty:
                        product.stock -= qty
                        product.save(update_fields=['stock'])

            return Response({
                'id': order.id,
                'total_price': float(order.total_price),
                'payment_method': order.payment_method,
                'payment_id': order.payment_id,
                'shipping_address': order.shipping_address,
                'status': order.status,
                'created_at': order.created_at.strftime('%Y-%m-%dT%H:%M:%SZ')
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class OrderDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


