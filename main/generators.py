from jinja2 import Template

class ConfigGenerator:
    """Генератор конфигураций"""
    
    def __init__(self, template, user_parameters):
        self.template = template
        self.user_parameters = user_parameters
        self.schema = template.parameter_schema
    
    def generate(self):
        """Генерация конфигурации"""
        self._validate()
        template = Template(self.template.template_content)
        return template.render(**self.user_parameters)
    
    def _validate(self):
        """Валидация параметров"""
        if not self.user_parameters:
            raise ValueError("Параметры не могут быть пустыми")
        
        for field_name, field_config in self.schema.items():
            if field_config.get('required', False):
                if field_name not in self.user_parameters:
                    raise ValueError(f"Поле '{field_name}' обязательно")