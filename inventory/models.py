from django.db import models


class Type(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Grade(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Color(models.Model):
    name = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name


class Width(models.Model):
    inches = models.DecimalField(max_digits=5, decimal_places=2, unique=True)

    def __str__(self):
        value = f"{self.inches:.2f}".rstrip("0").rstrip(".")
        return f'{value}"'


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


class TypeWidth(models.Model):
    """Defines which widths are valid for each inventory type"""

    type = models.ForeignKey(
        Type, on_delete=models.CASCADE, related_name="valid_widths"
    )
    width = models.ForeignKey(Width, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("type", "width")

    def __str__(self):
        return f"{self.type} - {self.width}"


class Inventory(models.Model):
    type = models.ForeignKey(Type, on_delete=models.PROTECT)
    grade = models.ForeignKey(Grade, on_delete=models.PROTECT)
    color = models.ForeignKey(Color, on_delete=models.PROTECT)
    width = models.ForeignKey(Width, on_delete=models.PROTECT)

    quantity = models.PositiveIntegerField(default=0)
    sku = models.CharField(max_length=100, unique=True)
    default_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    bundle_square_footage = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00
    )
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} {self.grade} {self.color} {self.width}"

    def get_display_name(self):
        """Get a formatted display name for the inventory item"""
        return f"{self.type.name} {self.grade.name}"

    def clean(self):
        """Validate that grade, color, and width are valid for this type"""
        from django.core.exceptions import ValidationError

        errors = {}

        # Check if grade is valid for this type
        if not self.type.valid_grades.filter(grade=self.grade).exists():
            errors["grade"] = f"{self.grade} is not valid for {self.type}"

        # Check if color is valid for this type
        if not self.type.valid_colors.filter(color=self.color).exists():
            errors["color"] = f"{self.color} is not valid for {self.type}"

        # Check if width is valid for this type
        if not self.type.valid_widths.filter(width=self.width).exists():
            errors["width"] = f"{self.width} is not valid for {self.type}"

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """Run clean before saving"""
        self.clean()
        super().save(*args, **kwargs)
