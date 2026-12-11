from django.contrib import admin


from .models import Play, Registro_Diario


@admin.register(Play)
class PlayAdmin(admin.ModelAdmin):
    list_display = ('name', 'date')


@admin.register(Registro_Diario)
class Registro_DiarioAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'confirmados')


#@admin.register(time_seq)
#class time_seqAdmin(admin.ModelAdmin):
#    list_display = ('fecha', 'beta','S','E','I','R')
