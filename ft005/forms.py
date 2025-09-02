# procesos/forms.py

from django import forms
from datetime import datetime
import os
from django.core.exceptions import ValidationError


class UploadFileForm(forms.Form):
    archivo = forms.FileField(label='Archivo Excel')
    
    def clean_archivo(self):
        archivo = self.cleaned_data['archivo']
        ext = os.path.splitext(archivo.name)[1]  # obtiene la extensión
        if ext not in ['.xlsx', '.xls']:
            raise ValidationError("Solo se permiten archivos .xlsx o .xls.")
        return archivo