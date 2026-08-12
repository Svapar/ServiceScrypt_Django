from django.db import models
from django.contrib.auth import get_user_model
import json

User = get_user_model()

STATUS_CHOICES = [
    ('draft', 'Черновик'),
    ('generated', 'Сгенерировано'),
    ('downloaded', 'Скачано'),
    ('error', 'Ошибка'),
]

class Vendor(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Вендор'
        verbose_name_plural = 'Вендоры'
    
    def __str__(self):
        return self.name

class ServiceType(models.Model):
    name = models.CharField(max_length=100)
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT, related_name='service_types')
    slug = models.SlugField()
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['vendor', 'slug']
        verbose_name = 'Тип сервиса'
        verbose_name_plural = 'Типы сервисов'
    
    def __str__(self):
        return f"{self.vendor.name} - {self.name}"

class ConfigTemplate(models.Model):
    name = models.CharField(max_length=200)
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT, related_name='templates')
    service_type = models.ForeignKey(ServiceType, on_delete=models.PROTECT, related_name='templates')
    
    # Используем TextField вместо JSONField
    parameter_schema = models.TextField(default='{}')
    template_content = models.TextField()
    dependency_rules = models.TextField(default='{}', blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Шаблон конфигурации'
        verbose_name_plural = 'Шаблоны конфигураций'
    
    def get_schema(self):
        try:
            return json.loads(self.parameter_schema)
        except:
            return {}
    
    def set_schema(self, data):
        self.parameter_schema = json.dumps(data, ensure_ascii=False)
    
    def get_rules(self):
        try:
            return json.loads(self.dependency_rules)
        except:
            return {}
    
    def set_rules(self, data):
        self.dependency_rules = json.dumps(data, ensure_ascii=False)
    
    def __str__(self):
        return f"{self.vendor.name} - {self.service_type.name} - {self.name}"

class GeneratedConfig(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='configs')
    template = models.ForeignKey(ConfigTemplate, on_delete=models.PROTECT, related_name='generated_configs')
    
    # Используем TextField вместо JSONField
    user_parameters = models.TextField(default='{}')
    output_config = models.TextField(blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    validated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Сгенерированная конфигурация'
        verbose_name_plural = 'Сгенерированные конфигурации'
    
    def get_parameters(self):
        try:
            return json.loads(self.user_parameters)
        except:
            return {}
    
    def set_parameters(self, data):
        self.user_parameters = json.dumps(data, ensure_ascii=False)
    
    def __str__(self):
        return f"Config #{self.id} - {self.user.username} - {self.template.name}"