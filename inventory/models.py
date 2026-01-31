from django.db import models


class InventoryType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Grade(models.Model):
    name = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class Color(models.Model):
    name = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name


class Size(models.Model):
    inches = models.PositiveIntegerField(unique=True)

    def __str__(self):
        return f'{self.inches}"'


class InventoryItem(models.Model):
    type = models.ForeignKey(InventoryType, on_delete=models.PROTECT)
    grade = models.ForeignKey(Grade, on_delete=models.PROTECT)
    color = models.ForeignKey(Color, on_delete=models.PROTECT)
    size = models.ForeignKey(Size, on_delete=models.PROTECT)

    quantity = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=100, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} {self.grade} {self.color} {self.size}"
