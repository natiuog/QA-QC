from django.core.management.base import BaseCommand
from excel_editor.models import ExcelFile
import pandas as pd
import os
from django.conf import settings


class Command(BaseCommand):
    help = 'Create a default Excel file if none exists'

    def handle(self, *args, **options):
        # Check if a default Excel file already exists
        if not ExcelFile.objects.filter(is_default=True).exists():
            # Create a default Excel file
            df = pd.DataFrame({
                'Name': ['John', 'Jane', 'Bob'],
                'Age': [25, 30, 35],
                'City': ['New York', 'London', 'Paris']
            })
            
            # Ensure the media directory exists
            excel_dir = os.path.join(settings.MEDIA_ROOT, 'excel_files')
            os.makedirs(excel_dir, exist_ok=True)
            
            default_file_path = os.path.join(excel_dir, 'default_data.xlsx')
            df.to_excel(default_file_path, index=False)
            
            # Create the ExcelFile object
            ExcelFile.objects.create(
                file='excel_files/default_data.xlsx',
                is_default=True
            )
            
            self.stdout.write(
                self.style.SUCCESS('Successfully created default Excel file')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Default Excel file already exists')
            )