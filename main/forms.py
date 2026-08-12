from django import forms
from .models import ConfigTemplate

class ConfigGenerationForm(forms.Form):
    """Форма для генерации конфигурации"""
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        self.fields['template'] = forms.ModelChoiceField(
            queryset=ConfigTemplate.objects.filter(is_active=True),
            label='Выберите тип устройства',
            widget=forms.Select(attrs={
                'class': 'form-select template-select',
                'id': 'template-select'
            })
        )
        
        self.fields['user_parameters'] = forms.JSONField(
            label='Параметры',
            required=True,
            widget=forms.HiddenInput()
        )