from django.db import models

class Provinsi(models.Model):
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    sd_negeri_swasta = models.IntegerField(default=0)
    smp_negeri_swasta = models.IntegerField(default=0)
    sma_negeri_swasta = models.IntegerField(default=0)

    def __str__(self):
        return self.name