from django.db import models


class Type(models.Model):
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


# Bridge tables to define valid attribute combinations per type
class TypeGrade(models.Model):
    """Defines which grades are valid for each inventory type"""

    type = models.ForeignKey(
        Type, on_delete=models.CASCADE, related_name="valid_grades"
    )
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("type", "grade")

    def __str__(self):
        return f"{self.type} - {self.grade}"


class TypeColor(models.Model):
    """Defines which colors are valid for each inventory type"""

    type = models.ForeignKey(
        Type, on_delete=models.CASCADE, related_name="valid_colors"
    )
    color = models.ForeignKey(Color, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("type", "color")

    def __str__(self):
        return f"{self.type} - {self.color}"


class TypeSize(models.Model):
    """Defines which sizes are valid for each inventory type"""

    type = models.ForeignKey(Type, on_delete=models.CASCADE, related_name="valid_sizes")
    size = models.ForeignKey(Size, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("type", "size")

    def __str__(self):
        return f"{self.type} - {self.size}"


class Inventory(models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT)
    grade = models.ForeignKey(Grade, on_delete=models.PROTECT)
    color = models.ForeignKey(Color, on_delete=models.PROTECT)
    size = models.ForeignKey(Size, on_delete=models.PROTECT)

    quantity = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=100, unique=True)
    default_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} {self.grade} {self.color} {self.size}"

    def get_display_name(self):
        """Get a formatted display name for the inventory item"""
        return f"{self.type.name} {self.grade.name}"

    def clean(self):
        """Validate that grade, color, and size are valid for this type"""
        from django.core.exceptions import ValidationError

        errors = {}

        # Check if grade is valid for this type
        if not self.type.valid_grades.filter(grade=self.grade).exists():
            errors["grade"] = f"{self.grade} is not valid for {self.type}"

        # Check if color is valid for this type
        if not self.type.valid_colors.filter(color=self.color).exists():
            errors["color"] = f"{self.color} is not valid for {self.type}"

        # Check if size is valid for this type
        if not self.type.valid_sizes.filter(size=self.size).exists():
            errors["size"] = f"{self.size} is not valid for {self.type}"

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """Run clean before saving"""
        self.clean()
        super().save(*args, **kwargs)
