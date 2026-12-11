from math import floor, isnan

from IPython.display import display
import pandas as pd
import numpy as np
import pandera as pa
import matplotlib.pyplot as plt
#%matplotlib ipympl

pd.option_context('display.max_rows', 100)

filepath = '../../data/BASE COVID19 AL 19 DE OCTUBRE_resumen.csv'
print(filepath)
dataset = pd.read_csv(filepath, sep=';', low_memory=False)

# Filter some empty rows
invalid_rows_by_pacient_code = [106600, 154524, 209026, 209036]

print(f'Dataset shape = {dataset.shape}')
with pd.option_context('display.max_columns', len(dataset.columns)):
    display(dataset[dataset['Codigo Paciente'].isin(invalid_rows_by_pacient_code)])

dataset = dataset[np.invert(dataset['Codigo Paciente'].isin(invalid_rows_by_pacient_code))]
print(f'Dataset shape = {dataset.shape}')

# Some invariants
notification_date_column_name = 'Fecha Notificación'
number_of_null_notification_dates = dataset[notification_date_column_name].isnull().sum()
print(f'Number of null entries in "{notification_date_column_name}" = {number_of_null_notification_dates}')

first_consultation_column_name = 'Fecha Primera Consulta'
number_of_null_consultation_dates = dataset[first_consultation_column_name].isnull().sum()
print(f'Number of null entries in "{first_consultation_column_name}" = {number_of_null_consultation_dates}')

# Fecha Notificación
column_name = 'Fecha Notificación'

# Grandes grupos
dataset[column_name] = dataset[column_name].apply(lambda x: x+'0' if str(x).endswith('/202') else x)
dataset[column_name] = dataset[column_name].apply(
    lambda x: x[:-3]+'2020' if str(x).endswith('/220') or str(x).endswith('/200') else x)

# Casos Puntuales
dataset[column_name] = dataset[column_name].apply(lambda x: '02/09/2020' if x == '2/9/5202' else x)
dataset[column_name] = dataset[column_name].apply(lambda x: '27/09/2020' if x == '27' else x)
dataset[column_name] = dataset[column_name].apply(lambda x: '28/09/2020' if x == '28/09/20/0' else x)
dataset[column_name] = dataset[column_name].apply(lambda x: '04/10/2020' if x == '410/2020' else x)
dataset[column_name] = dataset[column_name].apply(lambda x: '22/07/2020' if x == '22/' else x)

dataset[column_name] = pd.to_datetime(dataset[column_name], errors='raise', format='%d/%m/%Y')

number_of_invalid_notification_year = (dataset[column_name].dt.year != 2020).sum()
print(f'Number of "{column_name}" != 2020 = {number_of_invalid_notification_year}')

# Replace all years non-2020 to 2020
dataset[column_name] = dataset[column_name].apply(lambda x: x.replace(year=2020))

# Fecha Primera Consulta
column_name = 'Fecha Primera Consulta'

# Grandes grupos
dataset[column_name] = dataset[column_name].apply(lambda x: x[:-2]+'2020' if str(x).endswith('/20') else x)

dataset[column_name] = dataset[column_name].apply(
    lambda x: x[:-3]+'2020' if str(x).endswith('/200') or str(x).endswith('/220') or str(x).endswith('/201')
    or str(x).endswith('/202') else x)

dataset[column_name] = dataset[column_name].apply(
    lambda x: x[:-4]+'2020' if str(x).endswith('/2420') or str(x).endswith('/5202') else x)

# Casos Puntuales
dataset[column_name] = dataset[column_name].apply(lambda x: '25/09/2020' if x == '25/09/2520' else x)

dataset[column_name] = pd.to_datetime(dataset[column_name], errors='raise', format='%d/%m/%Y')

number_of_invalid_notification_year = (dataset[column_name].dt.year != 2020).sum()
print(f'Number of "{column_name}" != 2020 = {number_of_invalid_notification_year}')

# Replace all years non-2020 to 2020
dataset[column_name] = dataset[column_name].apply(lambda x: x.replace(year=2020))

# Fecha de Nacimiento
column_name = 'Fecha de Nacimiento'

# Casos Puntuales
dataset[column_name] = dataset[column_name].apply(lambda x: '30/10/1973' if x == '30/10/1073' else x) # Edad = 46, Notif. = 13/5/2020
dataset[column_name] = dataset[column_name].apply(lambda x: '15/01/1969' if x == '15/01/1169' else x) # Edad = 51, Notif. = 12/8/2020
dataset[column_name] = dataset[column_name].apply(lambda x: '13/11/1989' if x == '13/11/7998' else x) # Edad = 31, Notif. = 14/9/2020

dataset[column_name] = pd.to_datetime(dataset[column_name], errors='raise', format='%d/%m/%Y')

number_of_null_values = dataset[column_name].isnull().sum()
print(f'Number of null values in "{column_name}" = {number_of_null_values}')

# Age cleaning
dataset['Edad'] = dataset['Edad'].map(lambda x: 999 if x > 120 else x)
dataset['Edad'] = dataset['Edad'].replace(999, np.nan)

number_of_nan_age = dataset["Edad"].isnull().sum()
print(f'Number of NaN in "Edad" = {number_of_nan_age}')

number_of_constructible_age_values = (dataset['Edad'].isnull() & dataset['Fecha de Nacimiento'].notnull()).sum()
print(f'Number of not null "Fecha de Nacimiento" and NaN in "Edad" = {number_of_constructible_age_values}')

print(dataset['Edad'].describe())
dataset['Edad'].plot(kind='kde')

# Parse and cleaning of dates (review)

to_datetime_column_names = {  # 'Fecha Notificación': '%d/%m/%Y',
    'Fecha de Nacimiento': '%d/%m/%Y',
    # 'Fecha Primera Consulta': '%d/%m/%Y',
    'Fecha Hospitalización': '%d/%m/%Y',
    'Fecha Alta': '%d/%m/%Y',
    'Fecha Ingreso UCI': '%d/%m/%Y',
    'Fecha Egreso UCI': '%d/%m/%Y',
    'Fecha Fallecido': '%d/%m/%Y',
    'Fecha Toma': '%d/%m/%Y',
    'Fecha Cierre SARS CoV-2': '%d/%m/%Y'}


def convert_to_datetime(dataset, column_name: str, date_format: str):
    dataset[column_name] = pd.to_datetime(dataset[column_name], errors='coerce', format=date_format)


for column_name, date_format in to_datetime_column_names.items():
    convert_to_datetime(dataset, column_name, date_format)

# Correctly label missing values
column_name_vs_missing_value_indicators = {'Grupo Etareo': ['999 SD', '-1'],
                                           'Sexo': ['SD'],
                                           'Departamento Residencia': [],
                                           'Barrio Residencia': ['SIN DATOS'],
                                           'Desnutrición': ['SD'],
                                           'Obesidad': ['SD'],
                                           'Embarazada': ['SD'],
                                           'Viajó/Reside': ['SD'],
                                           'Contacto con Infectado': ['SD'],
                                           'Hospitalizado': ['SD'],
                                           'UCI': ['SD'],
                                           'Fallecido': ['SD'],
                                           'Clasificación Final SARS CoV-2': []}


def replace_indicators_and_convert_to_category(dataset, column_name: str, indicators):
    for indicator in indicators:
        dataset[column_name] = dataset[column_name].replace(indicator, np.nan)
    dataset[column_name] = dataset[column_name].astype('category')


for column_name, indicators in column_name_vs_missing_value_indicators.items():
    replace_indicators_and_convert_to_category(dataset, column_name, indicators)

# Extra column 'Edad Calculada' for data validation and missing value replacement
dataset['Edad Calculada'] = dataset['Fecha Notificación'].sub(dataset['Fecha de Nacimiento']) / np.timedelta64(1, 'Y')
dataset.loc[dataset['Edad Calculada'] <= 0.0, 'Edad Calculada'] = np.nan

dataset.loc[dataset['Edad'].isnull() & dataset['Edad Calculada'].notnull(), 'Edad'] = dataset['Edad Calculada']

# Missing values replacement

def range_checker_generator(lower_bound, upper_bound):
    return lambda x: (lower_bound <= x) & (x <= upper_bound) # [lower_bound, upper_bound]

age_range_mapping = {'< 1 año':      range_checker_generator(0, 0),
                     '1 a 4 años':   range_checker_generator(1, 4),
                     '5 a 14 años':  range_checker_generator(5, 14),
                     '15 a 19 años': range_checker_generator(15, 19),
                     '20 a 39 años': range_checker_generator(20, 39),
                     '40 a 49 años': range_checker_generator(40, 49),
                     '50 a 59 años': range_checker_generator(50, 59),
                     '60 y mas':     lambda x: 60 <= x}

def age_to_age_category(age):
    for age_category, range_checker in age_range_mapping.items():
        if range_checker(age):
            return age_category

dataset['Grupo Etareo Calculado'] = dataset.apply(lambda row: age_to_age_category(row['Edad']), axis=1)

x = dataset['Grupo Etareo'] != dataset['Grupo Etareo Calculado']
print(x.sum())

# Save all rows
output_filepath = '../../data/BASE COVID19 AL 19 DE OCTUBRE_limpio.csv'
with open(output_filepath, 'w') as output_file:
    dataset.to_csv(path_or_buf=output_file, index=False, sep=';', line_terminator='\n')

# Save only confirmed cases
filtered_output_filepath = '../../data/BASE COVID19 AL 19 DE OCTUBRE_confirmados.csv'
with open(filtered_output_filepath, 'w') as output_file:
    dataset[dataset['Clasificación Final SARS CoV-2'] == 'CONFIRMADO']\
    .to_csv(path_or_buf=output_file, index=False, sep=';', line_terminator='\n')