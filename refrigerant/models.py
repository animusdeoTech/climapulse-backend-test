from django.db import models


class Vessel(models.Model):
    name = models.CharField(max_length=100)
    content = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.content} kg)"