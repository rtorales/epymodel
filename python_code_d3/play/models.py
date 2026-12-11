from __future__ import unicode_literals

from django.db import models

class Play(models.Model):
    name = models.CharField(max_length=100)
    date = models.DateTimeField()

class Registro_Diario(models.Model):
    fecha = models.DateTimeField()
    descartados = models.IntegerField()
    pruebas = models.IntegerField()
    confirmados = models.IntegerField()
    Fallecidos = models.IntegerField()
    internados = models.IntegerField()
    internadosuti = models.IntegerField()

#class time_seq(models.Model):
#    fecha = models.DateTimeField()
#    beta = models.DecimalField(14,4)
#    S = models.DecimalField(14,4)
#    E = models.DecimalField(14,4)
#    I = models.DecimalField(14,4)
#    R = models.DecimalField(14,4)
