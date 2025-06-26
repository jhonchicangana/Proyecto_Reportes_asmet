# procesos/forms.py

from django import forms
from datetime import datetime
import os
from django.core.exceptions import ValidationError

opciones = [
    ('Seleccionar', 'Seleccionar'),
    ('GD-CTM', 'GD-CTM'),
    ('GD-RS', 'GD-RS'),
    ('GD-RD', 'GD-RC'),
    ('GD-PPT', 'GD-PPT'),
]

class UploadFileForm(forms.Form):
    archivo = forms.FileField(label='Archivo Excel')
    tipo_giro = forms.ChoiceField(
        label='Tipo Giro',
        choices=opciones,
        widget=forms.Select(attrs={
            'class': 'form-select w-auto d-inline'
        })
    )


    proceso = forms.CharField(
        label='Fecha Proceso',
        max_length=8,
        initial=datetime.today().strftime('%Y%m%d'),
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm w-auto d-inline',
            'placeholder': 'yyyymmdd',
            'pattern': '[0-9]{8}',
            'title': 'Formato: yyyymmdd (ej. 20250612)',
        })
            
    )
    
    def clean_archivo(self):
        archivo = self.cleaned_data['archivo']
        ext = os.path.splitext(archivo.name)[1]  # obtiene la extensión
        if ext not in ['.xlsx', '.xls']:
            raise ValidationError("Solo se permiten archivos .xlsx o .xls.")
        return archivo
