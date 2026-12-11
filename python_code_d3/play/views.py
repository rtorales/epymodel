from django.db import connections
from django.db.models import Count
from django.http import JsonResponse
from django.http.response import HttpResponse
from django.shortcuts import render
from .models import Play, Registro_Diario
from django.utils.translation import gettext as _
import pandas as pd
import datetime as dt
import json
import sqlite3
import os

import csv
import io
from django.shortcuts import render
from django.contrib import messages
# Create your views here.
# one parameter named request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def downloadCSV(request):
    # Create the HttpResponse object with the appropriate CSV header.
    response = HttpResponse()
    response['Content-Disposition'] = 'attachment; filename=proyeccion_generada.csv'
    # Create the CSV writer using the HttpResponse as the "file"
    line_count = 0
    writer = csv.writer(response)
    #crear
    dfR = pd.read_csv(os.path.join(BASE_DIR, 'data/proyR.csv'), header=0)
    dfH = pd.read_csv(os.path.join(BASE_DIR, 'data/proyH.csv'), header=0)
    dfU = pd.read_csv(os.path.join(BASE_DIR, 'data/proyU.csv'), header=0)
    dfF = pd.read_csv(os.path.join(BASE_DIR, 'data/proyF.csv'), header=0)
    #ajuste de dataframes
    df = pd.to_datetime(dfR['date'], errors='coerce')
    df = df.dt.strftime('%d-%m-%Y')
    df = df.to_frame()
    #proyectado
    df.insert(0, 'tipo', 'Proyectados')
    df.insert(1, 'Reportados', dfR['proj'])
    df.insert(2, 'Hospitalizados', dfH['proj'])
    df.insert(3, 'UTI', dfU['proj'])
    df.insert(3, 'Fallecidos', dfF['proj'])
    #2 semanas
    df.insert(5, 'Reportadosm2w', dfR['m2w'])
    df.insert(6, 'Hospitalizadosm2w', dfH['m2w'])
    df.insert(7, 'UTIm2w', dfU['m2w'])
    df.insert(8, 'Fallecidosm2w', dfF['m2w'])
    #10 aumento
    df.insert(5, 'ReportadosX10p', dfR['X10p_h'])
    df.insert(6, 'HospitalizadosX10p', dfH['X10p_h'])
    df.insert(7, 'UTIX10p', dfU['X10p_h'])
    df.insert(8, 'FallecidosX10p', dfF['X10p_h'])
    #20 reducción
    df.insert(5, 'ReportadosX20p', dfR['X20p_l'])
    df.insert(6, 'HospitalizadosX20p', dfH['X20p_l'])
    df.insert(7, 'UTIX20p', dfU['X20p_l'])
    df.insert(8, 'FallecidosX20p', dfF['X20p_l'])
    #meseta
    df.insert(5, 'Reportadoseq', dfR['eq'])
    df.insert(6, 'Hospitalizadoseq', dfH['eq'])
    df.insert(7, 'UTIeq', dfU['eq'])
    df.insert(8, 'Fallecidoseq', dfF['eq'])
    result = df.to_json(orient="records")
    #percentir25
    df.insert(5, 'Reportadosq25', dfR['q25'])
    df.insert(6, 'Hospitalizadosq25', dfH['q25'])
    df.insert(7, 'UTIq25', dfU['q25'])
    df.insert(8, 'Fallecidosq25', dfF['q25'])
    #percentir75
    df.insert(5, 'Reportadosq75', dfR['q75'])
    df.insert(6, 'Hospitalizadosq75', dfH['q75'])
    df.insert(7, 'UTIq75', dfU['q75'])
    df.insert(8, 'Fallecidosq75', dfF['q75'])
    #obtener
    #df = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    writer.writerow(df.columns)
    for row in df:
         writer.writerow(row[line_count])
         line_count += 1
    return response

def downloadCSV(request):
    #crear
    dfR = pd.read_csv(os.path.join(BASE_DIR, 'data/proyR.csv'), header=0)
    dfH = pd.read_csv(os.path.join(BASE_DIR, 'data/proyH.csv'), header=0)
    dfU = pd.read_csv(os.path.join(BASE_DIR, 'data/proyU.csv'), header=0)
    dfF = pd.read_csv(os.path.join(BASE_DIR, 'data/proyF.csv'), header=0)
    #ajuste de dataframes
    df = pd.to_datetime(dfR['date'], errors='coerce')
    df = df.dt.strftime('%d-%m-%Y')
    df = df.to_frame()
    #proyectado
    df.insert(0, 'tipo', 'Proyectados')
    df.insert(1, 'Reportados', dfR['proj'])
    df.insert(2, 'Hospitalizados', dfH['proj'])
    df.insert(3, 'UTI', dfU['proj'])
    df.insert(3, 'Fallecidos', dfF['proj'])
    #2 semanas
    df.insert(5, 'Reportadosm2w', dfR['m2w'])
    df.insert(6, 'Hospitalizadosm2w', dfH['m2w'])
    df.insert(7, 'UTIm2w', dfU['m2w'])
    df.insert(8, 'Fallecidosm2w', dfF['m2w'])
    #10 aumento
    df.insert(5, 'ReportadosX10p', dfR['X10p_h'])
    df.insert(6, 'HospitalizadosX10p', dfH['X10p_h'])
    df.insert(7, 'UTIX10p', dfU['X10p_h'])
    df.insert(8, 'FallecidosX10p', dfF['X10p_h'])
    #20 reducción
    df.insert(5, 'ReportadosX20p', dfR['X20p_l'])
    df.insert(6, 'HospitalizadosX20p', dfH['X20p_l'])
    df.insert(7, 'UTIX20p', dfU['X20p_l'])
    df.insert(8, 'FallecidosX20p', dfF['X20p_l'])
    #meseta
    df.insert(5, 'Reportadoseq', dfR['eq'])
    df.insert(6, 'Hospitalizadoseq', dfH['eq'])
    df.insert(7, 'UTIeq', dfU['eq'])
    df.insert(8, 'Fallecidoseq', dfF['eq'])
    result = df.to_json(orient="records")
    #percentir25
    df.insert(5, 'Reportadosq25', dfR['q25'])
    df.insert(6, 'Hospitalizadosq25', dfH['q25'])
    df.insert(7, 'UTIq25', dfU['q25'])
    df.insert(8, 'Fallecidosq25', dfF['q25'])
    #percentir75
    df.insert(5, 'Reportadosq75', dfR['q75'])
    df.insert(6, 'Hospitalizadosq75', dfH['q75'])
    df.insert(7, 'UTIq75', dfU['q75'])
    df.insert(8, 'Fallecidosq75', dfF['q75'])
    #obtener
    results = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=simulacion.csv'
    df.to_csv(path_or_buf=response, sep=';',float_format='%.2f', index=False, decimal=",")
    return response


def Registro_Diario_Upload(request):
    # declaring template
    template = "registro_diario_upload.html"
    data = Registro_Diario.objects.all()
    # prompt is a context variable that can have different values      depending on their context
    prompt = {
        'order': 'Ordenar el archivo CSV en el siguiente orden: fecha, descartados, pruebas, confirmados, Fallecidos, internados, internadosUTI',
        'profiles': data
    }
    # GET request returns the value of the data with the specified key.
    if request.method == "GET":
        return render(request, template, prompt)
    csv_file = request.FILES['file']
    # let's check if it is a csv file
    if not csv_file.name.endswith('.csv'):
        messages.error(request, 'Seleccione un csv válido')
    data_set = csv_file.read().decode('UTF-8')
    print(data_set[0])

    # setup a stream which is when we loop through each line we are able to handle a data in a stream
    io_string = io.StringIO(data_set)
    next(io_string)
    for column in csv.reader(io_string, delimiter=';'):
        _, created = Registro_Diario.objects.update_or_create(
            fecha=dt.datetime.strptime(column[0], "%d/%m/%y"),
            descartados= column[1],
            pruebas=column[2],
            confirmados=column[3],
            Fallecidos=column[4],
            internados=column[5],
            internadosuti=column[6])
    context = {}
    return render(request, template, context)

def graph(request):
    return render(request, 'graph.html')

def home(request):
    return render(request, 'charts.html', {"customers": 10})

def prueba(request):
    return render(request, 'prueba.html')

#class HomeView(View):
#    def get(self, request, *args, **kwargs):
#        return render(request, 'charts.html', {"customers": 10})


def data(request):
    data = Play.objects.all()
    return JsonResponse(list(data), safe=False)

def play_count_by_month(request):
    data = Play.objects.all() \
        .extra(
            select={
                'month': connections[Play.objects.db].ops.date_trunc_sql('month', 'date')
            }
        ) \
        .values('month') \
        .annotate(count_items=Count('id'))
    return JsonResponse(list(data), safe=False)


def numero_reproduccion(request):
    ##fecha inicial
    fecha = dt.date(2020, 3, 6)
    df2 = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    df2.rename(columns={'date': 'fecha'}, inplace=True)
    df = pd.to_datetime(df2['fecha'], errors='coerce')
    df = df.dt.strftime('%Y-%m-%d')
    df = df.to_frame()
    df.insert(1,'min',df2['beta_lo']*7)
    df.insert(2,'max',df2['beta_hi']*7)
    df.insert(3,'beta',df2['beta']*7)
    #df.rename(columns={'fecha': 'date'}, inplace=True)
    result = df.to_json(orient="records")
    #print(json.loads(result))
    return JsonResponse(json.loads(result), safe=False)


def proporciones(request):
    ##proporciones
    ##fecha inicial
    fecha = dt.date(2020, 3, 6)
    df = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_init_huf.csv'), header=0)
    df.insert(0, "fecha", fecha)
    #solo lamih
    lamih = df[df['nombre'].str.contains(
        "lamih")][['fecha', 'nombre', '2.5%', 'opt', '97.5%']]
    lamih['fecha'] = pd.to_datetime(lamih['fecha'], errors='coerce')
    lamih['nombre'] = (lamih['nombre'].str[5:].astype(int))
    lamih['fecha'] = [fecha + dt.timedelta(days=d) for d in lamih.nombre]
    lamih.drop('nombre', axis=1, inplace=True)
    lamih['fecha'] = pd.to_datetime(lamih['fecha'], errors='coerce')
    lamih.rename(columns={'2.5%': 'minih', 'opt': 'betaih',
                '97.5%': 'maxih'}, inplace=True)
    #solo lamif
    lamif = df[df['nombre'].str.contains(
        "lamif")][['fecha', 'nombre', '2.5%', 'opt', '97.5%']]
    lamif['fecha'] = pd.to_datetime(lamif['fecha'], errors='coerce')
    lamif['nombre'] = (lamif['nombre'].str[5:].astype(int))
    lamif['fecha'] = [fecha + dt.timedelta(days=d) for d in lamif.nombre]
    lamif.drop('nombre', axis=1, inplace=True)
    lamif['fecha'] = pd.to_datetime(lamif['fecha'], errors='coerce')
    lamif.rename(columns={'2.5%': 'minif', 'opt': 'betaif',
                '97.5%': 'maxif'}, inplace=True)
    #solo lamhu
    lamhu = df[df['nombre'].str.contains(
        "lamhu")][['fecha', 'nombre', '2.5%', 'opt', '97.5%']]
    lamhu['fecha'] = pd.to_datetime(lamhu['fecha'], errors='coerce')
    lamhu['nombre'] = (lamhu['nombre'].str[5:].astype(int))
    lamhu['fecha'] = [fecha + dt.timedelta(days=d) for d in lamhu.nombre]
    lamhu.drop('nombre', axis=1, inplace=True)
    lamhu['fecha'] = pd.to_datetime(lamhu['fecha'], errors='coerce')
    lamhu.rename(columns={'2.5%': 'minhu', 'opt': 'betahu',
                '97.5%': 'maxhu'}, inplace=True)
    #solo lamhf
    lamhf = df[df['nombre'].str.contains(
        "lamhf")][['fecha', 'nombre', '2.5%', 'opt', '97.5%']]
    lamhf['fecha'] = pd.to_datetime(lamhf['fecha'], errors='coerce')
    lamhf['nombre'] = (lamhf['nombre'].str[5:].astype(int))
    lamhf['fecha'] = [fecha + dt.timedelta(days=d) for d in lamhf.nombre]
    lamhf.drop('nombre', axis=1, inplace=True)
    lamhf['fecha'] = pd.to_datetime(lamhf['fecha'], errors='coerce')
    lamhf.rename(columns={'2.5%': 'minhf', 'opt': 'betahf',
                '97.5%': 'maxhf'}, inplace=True)
    #solo lamuf
    lamuf = df[df['nombre'].str.contains(
        "lamuf")][['fecha', 'nombre', '2.5%', 'opt', '97.5%']]
    lamuf['fecha'] = pd.to_datetime(lamuf['fecha'], errors='coerce')
    lamuf['nombre'] = (lamuf['nombre'].str[5:].astype(int))
    lamuf['fecha'] = [fecha + dt.timedelta(days=d) for d in lamuf.nombre]
    lamuf.drop('nombre', axis=1, inplace=True)
    lamuf['fecha'] = pd.to_datetime(lamuf['fecha'], errors='coerce')
    lamuf.rename(columns={'2.5%': 'minuf', 'opt': 'betauf',
                '97.5%': 'maxuf'}, inplace=True)
    #unir en un solo dataframe
    lam = pd.merge(lamih, lamif, on='fecha')
    lam = pd.merge(lam, lamhu, on='fecha')
    lam = pd.merge(lam, lamhf, on='fecha')
    lam = pd.merge(lam, lamuf, on='fecha')
    #df.rename(columns={'fecha': 'date'}, inplace=True)
    lam['fecha'] = pd.to_datetime(
        lam['fecha'], format='%Y-%m-%d').dt.strftime('%Y-%m-%d')
    #actualización

    dfnew = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfnew.rename(columns={'date': 'fecha', 'lamih_lo': 'minih', 'lamih': 'betaih', 'lamih_hi': 'maxih',
                                        'lamif_lo': 'minif', 'lamif': 'betaif', 'lamif_hi': 'maxif',
                                        'lamhu_lo': 'minhu', 'lamhu': 'betahu', 'lamhu_hi': 'maxhu',
                                        'lamhf_lo': 'minhf', 'lamhf': 'betahf', 'lamhf_hi': 'maxhf',
                                        'lamuf_lo': 'minuf', 'lamuf': 'betauf',  'lamuf_hi': 'maxuf'}, inplace=True)
    dfnew = dfnew[['fecha', 'minih', 'betaih', 'maxih', 'minif', 'betaif', 'maxif',
        'minhu', 'betahu', 'maxhu', 'minhf', 'betahf', 'maxhf', 'minuf',
        'betauf', 'maxuf']]
    dfnew = dfnew[dfnew.betaih.notnull()]
    result = dfnew.to_json(orient="records")
    ##lineas de lamih,lamif,lamhu,lamhf,lamuf
    ##selección multiples de lam para gráfico
    return JsonResponse(json.loads(result), safe=False)


def proyeccionR(request):
    #dataset proyección
    df2 = pd.read_csv(os.path.join(BASE_DIR, 'data/proyR.csv'), header=0)
    #proyecciones anteriores
    dfant = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'dailyR']]
    #proyecciones subregistro
    dfant_sub = pd.read_csv(os.path.join(
        BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfant_sub.rename(columns={'date': 'fecha'}, inplace=True)
    dfant_sub['fecha'] = pd.to_datetime(dfant_sub['fecha'], errors='coerce')
    dfant_sub['fecha'] = dfant_sub['fecha'].dt.strftime('%Y-%m-%d')
    dfant_sub = dfant_sub[['fecha', 'dailyR_sin_subRegistro']]
    #datos ant
    dfdatos = pd.read_csv(os.path.join(BASE_DIR, 'data/confirmado_diarios_revisado.csv'), header=0)
    dfmax = pd.read_csv(os.path.join(BASE_DIR, 'data/REGISTRO_DIARIO_Datos_completos_data.csv'), header=0, sep=';')
    Cantidad_Max = dfmax['Cantidad Pruebas'].max()
    dfdatos.rename(columns={'Fecha': 'fecha',
                            'Confirmado_diario': 'Reportados'}, inplace=True)
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%Y-%m-%d')
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%Y-%m-%d')
    dfdatos = dfdatos[['fecha', 'Reportados']]
    #ajustes de los datasets
    df2.rename(columns={'date': 'fecha'}, inplace=True)
    df = pd.to_datetime(df2['fecha'], errors='coerce')
    df = df.dt.strftime('%Y-%m-%d')
    df = df.to_frame()
    df.insert(1, 'peor', df2['unc_h'])
    df.insert(2, 'mejor', df2['unc_l'])
    df.insert(3, 'proy', df2['proj'])
    df.insert(4, 'eq', df2['eq'])
    df.insert(5, 'X2w', df2['m2w'])
    df.insert(6, 'X4w', df2['m4w'])
    df.insert(7, 'q25', df2['q25'])
    df.insert(8, 'q75', df2['q75'])
    df.insert(9, 'X10p', df2['X10p_h'])
    df.insert(10, 'X20p', df2['X20p_l'])
    df = pd.merge(df, dfant, on='fecha', how='outer')
    df = pd.merge(df, dfant_sub, on='fecha', how='outer')
    df = pd.merge(df, dfdatos, on='fecha', how='outer')
    df.insert(13, 'CapacidadMax', Cantidad_Max)
    df.insert(14, 'FechaCapacidadMax', dfdatos['fecha'].max())
    result = df.to_json(orient="records")
    #print(json.loads(result))
    return JsonResponse(json.loads(result), safe=False)

def proyeccionH(request):
    #dataset proyección
    df2 = pd.read_csv(os.path.join(BASE_DIR, 'data/proyH.csv'), header=0)
    #proyecciones anteriores
    dfant = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'H']]
    #datos ant
    dfdatos = pd.read_csv(os.path.join(BASE_DIR, 'data/REGISTRO_DIARIO_Datos_completos_data.csv'), header=0, sep=';')
    dfdatos.rename(columns={'Fecha': 'fecha',
                            'Internados Generales': 'Hospitalizados'}, inplace=True)
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%d-%m-%Y')
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%Y-%m-%d')
    dfdatos = dfdatos[['fecha', 'Hospitalizados']]
    #ajustes de los datasets
    df2.rename(columns={'date': 'fecha'}, inplace=True)
    df = pd.to_datetime(df2['fecha'], errors='coerce')
    df = df.dt.strftime('%Y-%m-%d')
    df = df.to_frame()
    df.insert(1, 'peor', df2['unc_h'])
    df.insert(2, 'mejor', df2['unc_l'])
    df.insert(3, 'proy', df2['proj'])
    df.insert(4, 'eq', df2['eq'])
    df.insert(5, 'X2w', df2['m2w'])
    df.insert(6, 'X4w', df2['m4w'])
    df.insert(7, 'q25', df2['q25'])
    df.insert(8, 'q75', df2['q75'])
    df.insert(9, 'X10p', df2['X10p_h'])
    df.insert(10, 'X20p', df2['X20p_l'])
    df = pd.merge(df, dfant, on='fecha', how='outer')
    df = pd.merge(df, dfdatos, on='fecha', how='outer')
    df.insert(13, 'CapacidadMax', 1319)
    df.insert(14, 'FechaCapacidadMax', '2020-12-31')
    result = df.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)


def proyeccionU(request):
    ##fecha inicial
    fecha = dt.date(2020, 3, 6)
    #dataset proyección
    df2 = pd.read_csv(os.path.join(BASE_DIR, 'data/proyU.csv'), header=0)
    #proyecciones anteriores
    dfant = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'U']]
    #datos ant
    dfdatos = pd.read_csv(os.path.join(BASE_DIR, 'data/REGISTRO_DIARIO_Datos_completos_data.csv'), header=0, sep=';')
    dfdatos.rename(columns={'Fecha': 'fecha',
                            'Internados UTI': 'UTI'}, inplace=True)
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%d-%m-%Y')
    dfdatos['fecha'] = pd.to_datetime(dfdatos['fecha'], errors='coerce')
    dfdatos['fecha'] = dfdatos['fecha'].dt.strftime('%Y-%m-%d')
    dfdatos = dfdatos[['fecha', 'UTI']]
    #ajustes de los datasets
    df2.rename(columns={'date': 'fecha'}, inplace=True)
    df = pd.to_datetime(df2['fecha'], errors='coerce')
    df = df.dt.strftime('%Y-%m-%d')
    df = df.to_frame()
    df.insert(1, 'peor', df2['unc_h'])
    df.insert(2, 'mejor', df2['unc_l'])
    df.insert(3, 'proy', df2['proj'])
    df.insert(4, 'eq', df2['eq'])
    df.insert(5, 'X2w', df2['m2w'])
    df.insert(6, 'X4w', df2['m4w'])
    df.insert(7, 'q25', df2['q25'])
    df.insert(8, 'q75', df2['q75'])
    df.insert(9, 'X10p', df2['X10p_h'])
    df.insert(10, 'X20p', df2['X20p_l'])
    df = pd.merge(df, dfant, on='fecha', how='outer')
    df = pd.merge(df, dfdatos, on='fecha', how='outer')
    df.insert(13, 'CapacidadMax', 461)
    df.insert(14, 'FechaCapacidadMax', '2020-12-31')
    result = df.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)


def proyeccionF(request):
    ##fecha inicial
    fecha = dt.date(2020, 3, 6)
    #dataset proyección
    df2 = pd.read_csv(os.path.join(BASE_DIR, 'data/proyF.csv'), header=0)
    #proyecciones anteriores
    dfant = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF.csv'), header=0)
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'dailyF']]
    #datos ant
    dfdatos = pd.read_csv(os.path.join(BASE_DIR, 'data/REGISTRO_DIARIO_Datos_completos_data.csv'), header=0, sep=';')
    Cantidad_Max = dfdatos['Cantidad Pruebas'].max()
    dfdatosF = pd.read_csv(os.path.join(BASE_DIR, 'data/Fallecidos_diarios_revisado.csv'), header=0)
    dfdatosF.rename(columns={'Fecha': 'fecha',
                             'Fallecido_diario': 'Fallecidos'}, inplace=True)
    dfdatosF['fecha'] = pd.to_datetime(dfdatosF['fecha'], errors='coerce')
    dfdatosF['fecha'] = dfdatosF['fecha'].dt.strftime('%Y-%m-%d')
    #dfdatosF['fecha'] = dfdatosF['fecha'].dt.strftime('%d-%m-%Y')
    dfdatosF['fecha'] = pd.to_datetime(dfdatosF['fecha'], errors='coerce')
    dfdatosF = dfdatosF[['fecha', 'Fallecidos']]
    #ajustes de los datasets
    df2.rename(columns={'date': 'fecha'}, inplace=True)
    df = pd.to_datetime(df2['fecha'], errors='coerce')
    df = df.dt.strftime('%Y-%m-%d')
    df = df.to_frame()
    df.insert(1, 'peor', df2['unc_h'])
    df.insert(2, 'mejor', df2['unc_l'])
    df.insert(3, 'proy', df2['proj'])
    df.insert(4, 'eq', df2['eq'])
    df.insert(5, 'X2w', df2['m2w'])
    df.insert(6, 'X4w', df2['m4w'])
    df.insert(7, 'q25', df2['q25'])
    df.insert(8, 'q75', df2['q75'])
    df.insert(9, 'X10p', df2['X10p_h'])
    df.insert(10, 'X20p', df2['X20p_l'])
    df = pd.merge(df, dfant, on='fecha', how='outer')
    dfdatosF['fecha'] = dfdatosF['fecha'].astype(str).tolist()
    df = pd.merge(df, dfdatosF, on='fecha', how='outer')
    df.insert(13, 'CapacidadMax', Cantidad_Max)
    df.insert(14, 'FechaCapacidadMax', dfdatosF['fecha'].max())
    result = df.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)


def proyecciones_resumen(request):
    dfRep = pd.read_csv(os.path.join(BASE_DIR, 'data/proyR.csv'), header=0)
    dfH = pd.read_csv(os.path.join(BASE_DIR, 'data/proyH.csv'), header=0)
    dfU = pd.read_csv(os.path.join(BASE_DIR, 'data/proyU.csv'), header=0)
    dfF = pd.read_csv(os.path.join(BASE_DIR, 'data/proyF.csv'), header=0)
    dfR = pd.read_csv(os.path.join(BASE_DIR, 'data/Rnumber.csv'), header=0)
    #ajuste de dataframes
    df = pd.to_datetime(dfRep['date'], errors='coerce')
    df = df.dt.strftime('%d-%m-%Y')
    df = df.to_frame()
    #proyectado
    df.insert(0, 'tipo', 'Proyectados')
    df.insert(1, 'Reportados', dfRep['proj'])
    df.insert(2, 'Hospitalizados', dfH['proj'])
    df.insert(3, 'UTI', dfU['proj'])
    df.insert(4, 'Fallecidos', dfF['proj'])
    df.insert(4, 'R', dfR['proj'])
    #2 semanas
    df.insert(5, 'Reportadosm2w', dfRep['m2w'])
    df.insert(6, 'Hospitalizadosm2w', dfH['m2w'])
    df.insert(7, 'UTIm2w', dfU['m2w'])
    df.insert(8, 'Fallecidosm2w', dfF['m2w'])
    df.insert(5, 'Rm2w', dfR['m2w'])
    #10 aumento
    df.insert(9, 'ReportadosX10p', dfRep['X10p_h'])
    df.insert(6, 'HospitalizadosX10p', dfH['X10p_h'])
    df.insert(7, 'UTIX10p', dfU['X10p_h'])
    df.insert(8, 'FallecidosX10p', dfF['X10p_h'])
    df.insert(9, 'RX10p', dfR['X10p_h'])
    #20 reducción
    df.insert(5, 'ReportadosX20p', dfRep['X20p_l'])
    df.insert(6, 'HospitalizadosX20p', dfH['X20p_l'])
    df.insert(7, 'UTIX20p', dfU['X20p_l'])
    df.insert(8, 'FallecidosX20p', dfF['X20p_l'])
    df.insert(5, 'RX20p', dfR['X20p_l'])
    #meseta
    df.insert(5, 'Reportadoseq', dfRep['eq'])
    df.insert(6, 'Hospitalizadoseq', dfH['eq'])
    df.insert(7, 'UTIeq', dfU['eq'])
    df.insert(8, 'Fallecidoseq', dfF['eq'])
    df.insert(5, 'Req', dfR['eq'])
    result = df.to_json(orient="records")
    #percentir25
    df.insert(5, 'Reportadosq25', dfRep['q25'])
    df.insert(6, 'Hospitalizadosq25', dfH['q25'])
    df.insert(7, 'UTIq25', dfU['q25'])
    df.insert(8, 'Fallecidosq25', dfF['q25'])
    df.insert(5, 'R25', dfR['q25'])
    #percentir75
    df.insert(5, 'Reportadosq75', dfRep['q75'])
    df.insert(6, 'Hospitalizadosq75', dfH['q75'])
    df.insert(7, 'UTIq75', dfU['q75'])
    df.insert(8, 'Fallecidosq75', dfF['q75'])
    df.insert(5, 'R75', dfR['q75'])
    result = df.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)


def susceptibles_inmunes(request):
    dfant = pd.read_csv(os.path.join(BASE_DIR, 'data/sim_SEIRHUF_test.csv'), header=0)
    #ajuste de dataframes
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'S_porciento', 'I_porciento', 'O_porciento']]
    dfant['S_porciento'] = dfant['S_porciento']
    dfant['I_porciento'] = dfant['I_porciento']
    dfant['O_porciento'] = dfant['O_porciento']
    dfant.rename(columns={'S_porciento': 'Susceptible',
                        'I_porciento': 'Infectados_Activos',
                        'O_porciento': 'Inmunidad'}, inplace=True)
    result = dfant.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)


def test(request):
    dfant = pd.read_csv(os.path.join(
        BASE_DIR, 'data/sim_SEIRHUF_test.csv'), header=0)
    #ajuste de dataframes
    dfant.rename(columns={'date': 'fecha'}, inplace=True)
    dfant['fecha'] = pd.to_datetime(dfant['fecha'], errors='coerce')
    dfant['fecha'] = dfant['fecha'].dt.strftime('%Y-%m-%d')
    dfant = dfant[['fecha', 'S_porciento', 'I_porciento', 'O_porciento']]
    dfant['S_porciento'] = dfant['S_porciento']
    dfant['I_porciento'] = dfant['I_porciento']
    dfant['O_porciento'] = dfant['O_porciento']
    dfant.rename(columns={'I_porciento': 'value',
                          'fecha': 'date'}, inplace=True)
    result = dfant.to_json(orient="records")
    return JsonResponse(json.loads(result), safe=False)
