from django.conf import settings
from django.conf.urls import url
from django.conf.urls.static import static

from .views import graph, prueba, home, data, play_count_by_month, numero_reproduccion, proporciones, Registro_Diario_Upload, proyeccionR, proyeccionH, proyeccionU, proyeccionF, downloadCSV, proyecciones_resumen, susceptibles_inmunes, test

urlpatterns = [
    url(r'^$', graph),
    url(r'^prueba', prueba),
    url(r'^home', home),
    url(r'^api-data', data),
    url(r'^api/play_count_by_month',
        play_count_by_month, name='play_count_by_month'),
    url(r'^api/numero_reproduccion',
        numero_reproduccion, name='numero_reproduccion'),
    url(r'^api/proporciones',
        proporciones, name='proporciones'),
    url(r'^api/proyeccionR',
        proyeccionR, name='proyeccionR'),
    url(r'^api/proyeccionH',
        proyeccionH, name='proyeccionH'),
    url(r'^api/proyeccionU',
        proyeccionU, name='proyeccionU'),
    url(r'^api/proyeccionF',
        proyeccionF, name='proyeccionF'),
    url(r'api/downloadCSV/', downloadCSV,
        name="downloadCSV"),
    url(r'api/proyecciones_resumen/', proyecciones_resumen,
        name="proyecciones_resumen"),
    url(r'api/susceptibles_inmunes/', susceptibles_inmunes,
        name="susceptibles_inmunes"),
    url(r'api/test/', test,
        name="test"),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

