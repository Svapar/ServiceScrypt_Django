from django.contrib import admin
from .models import Vendor, ServiceType, ConfigTemplate, GeneratedConfig

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ['name']}

@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'slug']
    list_filter = ['vendor']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ['name']}

@admin.register(ConfigTemplate)
class ConfigTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'service_type', 'is_active']
    list_filter = ['vendor', 'service_type', 'is_active']
    search_fields = ['name']
    fieldsets = (
        ('Основное', {
            'fields': ('name', 'vendor', 'service_type', 'is_active')
        }),
        ('Схема и шаблон', {
            'fields': ('parameter_schema', 'template_content', 'dependency_rules')
        }),
    )

@admin.register(GeneratedConfig)
class GeneratedConfigAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'template', 'status', 'created_at']
    list_filter = ['status', 'template', 'user']
    search_fields = ['user__username', 'template__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Основное', {
            'fields': ('user', 'template', 'status', 'validated')
        }),
        ('Данные', {
            'fields': ('user_parameters', 'output_config')
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )