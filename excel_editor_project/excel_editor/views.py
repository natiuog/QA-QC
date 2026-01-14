from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import ExcelFile
import pandas as pd
import json
import os
from pathlib import Path
from django.contrib import messages


def home(request):
    """Main view to display the Excel file editor."""
    # Get the default Excel file or create a default one if it doesn't exist
    excel_file_instance = ExcelFile.objects.filter(is_default=True).first()
    
    if not excel_file_instance:
        # Create a default Excel file if none exists
        import pandas as pd
        df = pd.DataFrame({
            'Name': ['John', 'Jane', 'Bob'],
            'Age': [25, 30, 35],
            'City': ['New York', 'London', 'Paris']
        })
        default_file_path = os.path.join(settings.MEDIA_ROOT, 'excel_files', 'default_data.xlsx')
        os.makedirs(os.path.dirname(default_file_path), exist_ok=True)
        df.to_excel(default_file_path, index=False)
        
        excel_file_instance = ExcelFile.objects.create(
            file='excel_files/default_data.xlsx',
            is_default=True
        )
    
    # Load the Excel file data
    file_path = os.path.join(settings.MEDIA_ROOT, excel_file_instance.file.name)
    if os.path.exists(file_path):
        df = pd.read_excel(file_path)
        # Convert DataFrame to JSON-serializable format
        data = {
            'columns': df.columns.tolist(),
            'rows': df.to_dict(orient='records')
        }
    else:
        # If file doesn't exist, create empty data
        data = {
            'columns': [],
            'rows': []
        }
    
    return render(request, 'excel_editor/home.html', {'initial_data': json.dumps(data)})


@csrf_exempt
def save_excel(request):
    """Save edited Excel data."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            edited_data = data.get('data', [])
            
            # Convert the data back to a DataFrame
            if edited_data:
                df = pd.DataFrame(edited_data)
            else:
                # If no data provided, create an empty DataFrame
                df = pd.DataFrame()
            
            # Save back to the current Excel file
            excel_file_instance = ExcelFile.objects.filter(is_default=True).first()
            if not excel_file_instance:
                # Create default file if it doesn't exist
                default_file_path = os.path.join(settings.MEDIA_ROOT, 'excel_files', 'default_data.xlsx')
                os.makedirs(os.path.dirname(default_file_path), exist_ok=True)
                excel_file_instance = ExcelFile.objects.create(
                    file='excel_files/default_data.xlsx',
                    is_default=True
                )
            
            file_path = os.path.join(settings.MEDIA_ROOT, excel_file_instance.file.name)
            df.to_excel(file_path, index=False)
            
            return JsonResponse({'status': 'success', 'message': 'Excel file saved successfully'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})


def download_excel(request):
    """Download the current Excel file."""
    excel_file_instance = ExcelFile.objects.filter(is_default=True).first()
    
    if excel_file_instance:
        file_path = os.path.join(settings.MEDIA_ROOT, excel_file_instance.file.name)
        
        if os.path.exists(file_path):
            with open(file_path, 'rb') as excel:
                response = HttpResponse(
                    excel.read(),
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
                response['Content-Disposition'] = f'attachment; filename={os.path.basename(file_path)}'
                return response
    
    return HttpResponse('File not found', status=404)


def upload_excel(request):
    """Upload a new Excel file."""
    if request.method == 'POST' and request.FILES.get('excel_file'):
        uploaded_file = request.FILES['excel_file']
        
        # Check if the uploaded file is an Excel file
        if not (uploaded_file.name.endswith('.xlsx') or uploaded_file.name.endswith('.xls')):
            messages.error(request, 'Please upload a valid Excel file (.xlsx or .xls)')
            return redirect('home')
        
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
        return redirect('home')
    
    messages.error(request, 'No file was uploaded.')
    return redirect('home')
