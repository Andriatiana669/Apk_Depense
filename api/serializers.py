from rest_framework import serializers
from .models import User, Agency, PrestationType, AppelOffres


class AgencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Agency
        fields = ['id', 'name']


class UserSerializer(serializers.ModelSerializer):
    agence = AgencySerializer(read_only=True)
    agence_id = serializers.PrimaryKeyRelatedField(write_only=True, source='agence', queryset=Agency.objects.all(), required=False, allow_null=True)
    password = serializers.CharField(write_only=True, required=False)
    prestation_types = serializers.SerializerMethodField(read_only=True)
    prestation_type_ids = serializers.PrimaryKeyRelatedField(write_only=True, many=True, source='prestation_types', queryset=PrestationType.objects.all(), required=False)

    def get_prestation_types(self, obj):
        return [{'id': p.id, 'name': p.name} for p in obj.prestation_types.all()]

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'agence', 'agence_id', 'poste', 'photo', 'prestation_types', 'prestation_type_ids', 'password', 'last_login', 'date_joined']
        read_only_fields = ['last_login', 'date_joined']

    def create(self, validated_data):
        # handle agence and password; new users are inactive until admin validation
        agence_data = validated_data.pop('agence', None)
        password = validated_data.pop('password', None)
        DEFAULT_PASSWORD = 'groupeparera*25'
        prestation_types = validated_data.pop('prestation_types', None)
        user = User(**validated_data)
        if agence_data:
            user.agence = agence_data
        # set default password if none provided
        if password:
            user.set_password(password)
        else:
            user.set_password(DEFAULT_PASSWORD)
        # new registrations require admin approval
        user.is_active = False
        user.save()
        # set prestation types if provided
        if prestation_types:
            user.prestation_types.set(prestation_types)
        return user


class PrestationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrestationType
        fields = ['id', 'name', 'created_at', 'created_by']
        read_only_fields = ['created_at', 'created_by']

    def create(self, validated_data):
        # set created_by to the current user
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class AppelOffresSerializer(serializers.ModelSerializer):
    # Nested serializers pour relations (optionnel, pour API complète)
    responsable_com = UserSerializer(read_only=True)
    responsable_com_id = serializers.PrimaryKeyRelatedField(write_only=True, source='responsable_com', queryset=User.objects.all())
    responsable_ca = UserSerializer(read_only=True)
    responsable_ca_id = serializers.PrimaryKeyRelatedField(write_only=True, source='responsable_ca', queryset=User.objects.all())
    prestations = PrestationTypeSerializer(many=True, read_only=True)
    prestation_ids = serializers.PrimaryKeyRelatedField(write_only=True, many=True, source='prestations', queryset=PrestationType.objects.all())

    class Meta:
        model = AppelOffres
        fields = '__all__'  # Ou liste explicite pour sécurité
        read_only_fields = ['created_at', 'created_by', 'updated_at']

    def create(self, validated_data):
        # set created_by to the current user
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)