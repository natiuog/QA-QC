from django.db import models
import os
from pathlib import Path


class ExcelFile(models.Model):
    """Model to represent an Excel file."""
    file = models.FileField(upload_to='excel_files/', default='excel_files/default_data.xlsx')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_default = models.BooleanField(default=True)
    
    def __str__(self):
        return self.file.name
