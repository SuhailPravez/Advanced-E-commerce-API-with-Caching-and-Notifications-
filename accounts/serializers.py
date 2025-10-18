from rest_framework import serializers
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'password', 'address', 'phone')

    def create(self, validated_data):
        user = User(
            email=validated_data['email'],
            username=validated_data.get('username', validated_data['email'])
        )
        user.set_password(validated_data['password'])
        user.address = validated_data.get('address', '')
        user.phone = validated_data.get('phone', '')
        user.save()
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'address', 'phone')
