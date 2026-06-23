# xapp/models.py

from django.db import models


class ItemMaster(models.Model):
    id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=255)
    description = models.TextField()
    has_expiry = models.BooleanField(default=False)
    has_entry_number = models.BooleanField(default=False)

    def __str__(self):
        return self.item_name


class GoodsIn(models.Model):
    id = models.AutoField(primary_key=True)
    item = models.ForeignKey(ItemMaster, on_delete=models.CASCADE, related_name='goods_in')
    quantity = models.IntegerField()
    expiry_date = models.DateField(null=True, blank=True)
    entry_number = models.IntegerField(null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item.item_name} - {self.quantity}"


class GoodsOut(models.Model):
    id = models.AutoField(primary_key=True)
    item = models.ForeignKey(ItemMaster, on_delete=models.CASCADE, related_name='goods_out')
    quantity = models.IntegerField()
    date_removed = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item.item_name} - {self.quantity}"