from django.contrib import admin
from django.shortcuts import render, redirect
from django.urls import path
from django.contrib import messages
from .models import ExcelFile
import pandas as pd
import os
from django.conf import settings


@admin.register(ExcelFile)
class ExcelFileAdmin(admin.ModelAdmin):
    list_display = ('file', 'uploaded_at', 'is_default')
    list_filter = ('is_default', 'uploaded_at')
    search_fields = ('file',)
    readonly_fields = ('uploaded_at',)
    
    def get_urls(self):
        from . import views
        urls = super().get_urls()
        custom_urls = [
            path('manage-excel/', self.admin_site.admin_view(self.manage_excel), name='manage-excel'),
        ]
        return custom_urls + urls
    
    def manage_excel(self, request):
        """Custom admin view for Excel file management"""
        context = dict(
            self.admin_site.each_context(request),
            title='Excel File Management',
        )
        
        if request.method == 'POST':
            if 'upload_file' in request.POST and request.FILES.get('excel_file'):
                uploaded_file = request.FILES['excel_file']
                
                # Check if the uploaded file is an Excel file
                if not (uploaded_file.name.endswith('.xlsx') or uploaded_file.name.endswith('.xls')):
                    messages.error(request, 'Please upload a valid Excel file (.xlsx or .xls)')
                    return redirect('../manage-excel/')
                
                # Delete the old default file if it exists
                old_default = ExcelFile.objects.filter(is_default=True).first()
                if old_default:
                    old_file_path = os.path.join(settings.MEDIA_ROOT, old_default.file.name)
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                    old_default.delete()
                
                # Create a new ExcelFile instance with the uploaded file
                excel_file_instance = ExcelFile.objects.create(
                    file=uploaded_file,
                    is_default=True
                )
                
                messages.success(request, 'Excel file uploaded successfully!')
                return redirect('../manage-excel/')
        
        # Get the current default file
        excel_file_instance = ExcelFile.objects.filter(is_default=True).first()
        data_preview = None
        if excel_file_instance:
            file_path = os.path.join(settings.MEDIA_ROOT, excel_file_instance.file.name)
            if os.path.exists(file_path):
                df = pd.read_excel(file_path)
                # Limit preview to first 10 rows
                data_preview = df.head(10).to_html(classes='table table-striped', table_id='preview-table')
        
        context['excel_file'] = excel_file_instance
        context['data_preview'] = data_preview
        
        return render(request, 'admin/excel_management.html', context)

    def save_model(self, request, obj, form, change):
        # If setting this as default, unset others
        if obj.is_default:
            ExcelFile.objects.update(is_default=False)
        super().save_model(request, obj, form, change)
