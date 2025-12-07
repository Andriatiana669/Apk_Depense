from rest_framework import serializers
from .models import User, Agency, PrestationType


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
		agence = validated_data.pop('agence', None)
		password = validated_data.pop('password', None)
		DEFAULT_PASSWORD = 'groupeparera*25'
		prestation_types = validated_data.pop('prestation_types', None)
		user = User(**validated_data)
		if agence:
			user.agence = agence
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




