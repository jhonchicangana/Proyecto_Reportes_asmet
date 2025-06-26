# procesos/forms.py

from django import forms
from datetime import datetime


class PlanoGsForm(forms.Form):
     fecha_pago = forms.DateField(
        label="Fecha de Pago",
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True
    )
     
     fecha_autorizacion = forms.DateField(
        label="Fecha de Autorización",
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True
    )
      
     tipos_operacion = forms.CharField(
        label="Tipos de Operación (ej: 123,456,789)",
        widget=forms.TextInput(attrs={'placeholder': '123,456,789'}),
        required=True
    )
     
     valor_validacion = forms.DecimalField(
        label="Ingrese valor total",
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )