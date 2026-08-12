from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, DeleteView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.db.models import ProtectedError

from .models import Vendor, GeneratedConfig
from .forms import ConfigGenerationForm
from .generators import ConfigGenerator

def home(request):
    """Главная страница"""
    vendors = Vendor.objects.filter(is_active=True)
    return render(request, 'main/home.html', {'vendors': vendors})

class ConfigGenerateView(LoginRequiredMixin, FormView):
    """Генерация конфигурации"""
    template_name = 'main/config_generate.html'
    form_class = ConfigGenerationForm
    success_url = reverse_lazy('main:config_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        
        template_id = self.kwargs.get('template_id')
        if template_id:
            kwargs['initial'] = {'template': template_id}
        
        return kwargs
    
    def form_valid(self, form):
        template = form.cleaned_data['template']
        user_parameters = form.cleaned_data['user_parameters']
        
        generator = ConfigGenerator(template, user_parameters)
        
        try:
            output = generator.generate()
            status = 'generated'
            validated = True
            messages.success(self.request, 'Конфигурация успешно сгенерирована!')
        except Exception as e:
            output = f"Ошибка: {str(e)}"
            status = 'error'
            validated = False
            messages.error(self.request, f'Ошибка: {str(e)}')
        
        config = GeneratedConfig.objects.create(
            user=self.request.user,
            template=template,
            user_parameters=user_parameters,
            output_config=output,
            status=status,
            validated=validated
        )
        
        return redirect('main:config_detail', pk=config.pk)

class ConfigListView(LoginRequiredMixin, ListView):
    """Список конфигураций"""
    model = GeneratedConfig
    template_name = 'main/config_list.html'
    context_object_name = 'configs'
    paginate_by = 10
    
    def get_queryset(self):
        return GeneratedConfig.objects.filter(user=self.request.user)

class ConfigDetailView(LoginRequiredMixin, DetailView):
    """Детальный просмотр"""
    model = GeneratedConfig
    template_name = 'main/config_detail.html'
    context_object_name = 'config'
    
    def get_queryset(self):
        return GeneratedConfig.objects.filter(user=self.request.user)

class ConfigDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление конфигурации"""
    model = GeneratedConfig
    template_name = 'main/config_confirm_delete.html'
    success_url = reverse_lazy('main:config_list')
    
    def get_queryset(self):
        return GeneratedConfig.objects.filter(user=self.request.user)

@login_required
def download_config(request, pk):
    """Скачивание конфигурации"""
    config = get_object_or_404(GeneratedConfig, pk=pk, user=request.user)
    
    if config.status == 'error':
        messages.error(request, 'Нельзя скачать конфигурацию с ошибкой')
        return redirect('main:config_detail', pk=pk)
    
    config.status = 'downloaded'
    config.save()
    
    response = HttpResponse(config.output_config, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="config_{config.id}.txt"'
    
    messages.success(request, 'Конфигурация скачана!')
    return response