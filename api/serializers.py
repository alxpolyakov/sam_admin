from rest_framework import serializers


class ShopReportSerializer(serializers.Serializer):
    total = serializers.DecimalField(decimal_places=2, max_digits=10, default=0)
    cache = serializers.DecimalField(decimal_places=2, max_digits=10)
    bank = serializers.DecimalField(decimal_places=2, max_digits=10)
    card = serializers.DecimalField(decimal_places=2, max_digits=10)
    goods = serializers.DecimalField(decimal_places=2, max_digits=10)
    services = serializers.DecimalField(decimal_places=2, max_digits=10)
    # shop = serializers.SerializerMethodField('get_shop')
    id = serializers.IntegerField()
    name = serializers.CharField(max_length=255)
    sort = serializers.IntegerField()






