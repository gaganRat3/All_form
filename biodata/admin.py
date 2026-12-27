from django.contrib import admin
from django.utils.html import format_html
from .models import ExcelFile, MumbaiMaharashtraBiodata, BhudevSammelanRegistration
# Mumbai Maharashtra Biodata Admin


import io, os, zipfile
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as OpenpyxlImage
from io import BytesIO
from django.http import HttpResponse
from PIL import Image as PILImage

@admin.register(MumbaiMaharashtraBiodata)
class MumbaiMaharashtraBiodataAdmin(admin.ModelAdmin):
    list_display = (
        'serial_number', 'name', 'gender', 'dob', 'marital', 'disability', 'tob', 'birthPlace', 'city', 'country', 'visa',
        'height', 'weight', 'education', 'educationDetail', 'occupationCat', 'occupationDetails', 'salary', 'shani',
        'hobbies', 'father', 'mother', 'fatherWp', 'motherWp', 'caste', 'gotra', 'kuldevi', 'siblings',
        'eating_habbits', 'alcohol', 'smoke', 'other_habbit', 'legal_case', 'locChoice', 'ageGap', 'eduChoice',
        'otherChoice', 'who', 'regMobile', 'resCat', 'nadi', 'email', 'whatsapp', 'photo', 'declaration', 'submitted_at'
    )
    search_fields = (
        'name', 'city', 'email', 'whatsapp', 'father', 'mother', 'occupationDetails', 'caste', 'gotra', 'kuldevi',
        'siblings', 'educationDetail', 'regMobile', 'who'
    )
    list_filter = (
        'gender', 'marital', 'city', 'education', 'occupationCat', 'submitted_at', 'country', 'visa', 'resCat', 'nadi'
    )
    readonly_fields = ('submitted_at',)
    ordering = ['-submitted_at']

    actions = [
        'export_selected_to_excel',
        'export_selected_to_excel_with_images',
        'export_selected_to_excel_without_images',
        'download_images_zip',
    ]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('submitted_at')

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Serial No.'
    serial_number.admin_order_field = None

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    @admin.action(description='Download candidate images as ZIP')
    def download_images_zip(self, request, queryset):
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for obj in queryset:
                if hasattr(obj, 'photo') and obj.photo:
                    try:
                        img_path = obj.photo.path
                        if os.path.exists(img_path):
                            sr_number = self.serial_number(obj)
                            name = obj.name.replace(' ', '_') if hasattr(obj, 'name') else ''
                            dob = obj.dob.replace(' ', '_') if hasattr(obj, 'dob') else ''
                            filename = f"{sr_number}_{name}_{dob}{os.path.splitext(img_path)[1]}"
                            zip_file.write(img_path, f"mumbai_maharashtra_photos/{filename}")
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=mumbai_maharashtra_photos.zip'
        return response

    @admin.action(description='Export selected Mumbai Maharashtra Forms to Excel (with images)')
    def export_selected_to_excel_with_images(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Mumbai Maharashtra Forms"
        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Photo', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        row_num = 2
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            row = [
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, '', obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ]
            ws.append(row)
            # Embed photo if available
            if hasattr(obj, 'photo') and obj.photo:
                try:
                    img_path = obj.photo.path
                    if os.path.exists(img_path):
                        pil_img = PILImage.open(img_path)
                        img_byte_arr = BytesIO()
                        pil_img.thumbnail((100, 100))
                        pil_img.save(img_byte_arr, format='PNG')
                        img_byte_arr.seek(0)
                        img = OpenpyxlImage(img_byte_arr)
                        img.width = 80
                        img.height = 80
                        img_col = headers.index('Photo') + 1
                        img.anchor = f"{get_column_letter(img_col)}{row_num}"
                        ws.add_image(img)
                        ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=mumbai_maharashtra_forms_with_images.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export selected Mumbai Maharashtra Forms to Excel (without images)')
    def export_selected_to_excel_without_images(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Mumbai Maharashtra Forms"
        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            ws.append([
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=mumbai_maharashtra_forms_without_images.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export selected Mumbai Maharashtra Forms to Excel')
    def export_selected_to_excel(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Mumbai Maharashtra Forms"
        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            ws.append([
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=mumbai_maharashtra_forms.xlsx'
        wb.save(response)
        return response

@admin.register(ExcelFile)
class ExcelFileAdmin(admin.ModelAdmin):
    list_display = ('file', 'uploaded_at')

@admin.register(BhudevSammelanRegistration)
class BhudevSammelanRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'candidate_name', 'candidate_gender', 'registrant_mobile', 'candidate_current_city',
        'payment_status_badge', 'submitted_at'
    )
    list_filter = ('candidate_gender', 'payment_status', 'confirmation_status', 'candidate_current_city')
    search_fields = ('candidate_name', 'registrant_mobile', 'email', 'whatsapp_number', 'candidate_current_city')
    readonly_fields = ('submitted_at',)
    ordering = ('-submitted_at',)
    actions = ['mark_payment_success', 'mark_payment_pending']

    def payment_status_badge(self, obj):
        status = obj.payment_status or 'pending'
        colors = {
            'pending': '#f59e0b',
            'paid': '#16a34a',
            'partial': '#3b82f6',
            'unpaid': '#ef4444',
        }
        label = obj.get_payment_status_display() if hasattr(obj, 'get_payment_status_display') else status.title()
        color = colors.get(status, '#64748b')
        return format_html(
            '<span style="display:inline-block;padding:6px 12px;border-radius:999px;background:{};color:#fff;font-weight:700;font-size:12px;min-width:120px;text-align:center;">{}</span>',
            color,
            label,
        )
    payment_status_badge.short_description = 'Payment Status'

    @admin.action(description='Mark selected as Payment Success')
    def mark_payment_success(self, request, queryset):
        queryset.update(payment_status='paid')

    @admin.action(description='Mark selected as Pending')
    def mark_payment_pending(self, request, queryset):
        queryset.update(payment_status='pending')

from django.contrib import admin
from .models import FlipBookAccessRegistration, GetTogetherRegistration, BncBnfApplication, StudentBookResaleRegistration
from .models_referral_program import ReferralProgram
# Register StudentBookResaleRegistration in admin
@admin.register(StudentBookResaleRegistration)
class StudentBookResaleRegistrationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'father_name', 'mother_name', 'dob', 'gender', 'standard', 'school', 'board', 'mother_whatsapp', 'father_whatsapp', 'area', 'participate', 'submitted_at')
    search_fields = ('student_name', 'father_name', 'mother_name', 'school', 'area')
    list_filter = ('gender', 'standard', 'board', 'area', 'participate')
    readonly_fields = ('submitted_at',)

# Register ReferralProgram in admin
@admin.register(ReferralProgram)
class ReferralProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'candidate_name', 'candidate_gender', 'candidate_dob', 'mobile_no', 'whatsapp_no', 'created_at')
    search_fields = ('name', 'city', 'candidate_name', 'mobile_no', 'whatsapp_no')
    list_filter = ('candidate_gender', 'city', 'created_at')
    readonly_fields = ('created_at',)

# Register FlipBookAccessRegistration in admin
@admin.register(FlipBookAccessRegistration)
class FlipBookAccessRegistrationAdmin(admin.ModelAdmin):
    list_display = ('candidate_name', 'dob', 'gender', 'city', 'whatsapp', 'email', 'submitted_at')
    search_fields = ('candidate_name', 'city', 'whatsapp', 'email')
    list_filter = ('gender', 'city')

# Register GetTogetherRegistration in admin
@admin.register(GetTogetherRegistration)
class GetTogetherRegistrationAdmin(admin.ModelAdmin):
    list_display = ('candidate_name', 'gender', 'dob', 'city', 'whatsapp', 'members', 'submitted_at')
    search_fields = ('candidate_name', 'city', 'whatsapp')
    list_filter = ('gender', 'city', 'members', 'submitted_at')
    readonly_fields = ('submitted_at', 'id')
    actions = ['export_as_csv', 'export_as_excel']
    
    @admin.action(description='Export selected registrations to CSV')
    def export_as_csv(self, request, queryset):
        """Export Get-Together registrations to CSV format"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=get_together_registrations.csv'
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Candidate Name', 'Gender', 'Date of Birth', 'City', 'WhatsApp No.', 'Members', 'Submitted At'])
        
        for registration in queryset:
            writer.writerow([
                registration.id,
                registration.candidate_name,
                registration.get_gender_display(),
                registration.dob.strftime('%Y-%m-%d'),
                registration.city,
                registration.whatsapp,
                registration.get_members_display(),
                registration.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])
        
        return response
    
    @admin.action(description='Export selected registrations to Excel')
    def export_as_excel(self, request, queryset):
        """Export Get-Together registrations to Excel format"""
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from django.http import HttpResponse
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Get-Together Registrations"
        
        # Define headers
        headers = ['ID', 'Candidate Name', 'Gender', 'Date of Birth', 'City', 'WhatsApp No.', 'Members', 'Submitted At']
        ws.append(headers)
        
        # Style header row
        header_fill = PatternFill(start_color='A8652C', end_color='A8652C', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF', size=11)
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Set column widths
        column_widths = [8, 20, 12, 15, 15, 15, 15, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width
        
        # Add data rows
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row_num, registration in enumerate(queryset, 2):
            row_data = [
                registration.id,
                registration.candidate_name,
                registration.get_gender_display(),
                registration.dob.strftime('%Y-%m-%d'),
                registration.city,
                registration.whatsapp,
                registration.get_members_display(),
                registration.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
            ]
            ws.append(row_data)
            
            # Apply styling to data rows
            for col_num, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col_num)
                cell.border = border
                cell.alignment = Alignment(horizontal='left', vertical='center')
                
                # Center align certain columns
                if col_num in [1, 3, 7]:  # ID, Gender, Members
                    cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=get_together_registrations.xlsx'
        wb.save(response)
        return response
    
from .models import AdvancePassBooking, AdvanceEntryPassBooking, AdvanceBuffetLunchBooking, BookletLibrarySubmission, FortyPlusSammelan, BhudevKalakaar2026Registration, SaurasthraKutchSammelan, CandidateBiodata, SamstaGujaratRegistration
# Register CandidateBiodata in admin
@admin.register(CandidateBiodata)
class CandidateBiodataAdmin(admin.ModelAdmin):
    list_display = ('candidate_name', 'gender', 'registrant_mobile', 'candidate_current_city', 'dob', 'marital_status', 'birth_time', 'birth_place', 'residence_area_category')
    search_fields = ('candidate_name', 'registrant_mobile', 'candidate_current_city', 'birth_place')
    list_filter = ('gender', 'marital_status', 'residence_area_category')
from .admin_37th_sammelan import *
from .admin_38th_sammelan import *
from .admin_nri_sammelan import *
from .admin_marriage_done import *
from .admin_mangalfera_sammelan import *
from .admin_diwali_gift import *
from .admin_diwali_giftcard import *
from .admin_samuh_janoi import *
from .admin_nri_zoom_2027 import *

@admin.register(FortyPlusSammelan)
class FortyPlusSammelanAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'name', 'gender', 'dob', 'marital', 'disability', 'tob', 'birthPlace', 'city', 'country', 'visa', 'height', 'weight',
        'education', 'educationDetail', 'occupationCat', 'occupationDetails', 'salary', 'shani', 'nadi', 'father', 'mother',
        'fatherWp', 'motherWp', 'caste', 'gotra', 'kuldevi', 'siblings', 'eating_habbits', 'alcohol', 'smoke', 'other_habbit',
        'legal_case', 'locChoice', 'ageGap', 'eduChoice', 'otherChoice', 'who', 'regMobile', 'resCat', 'hobbies', 'email', 'whatsapp',
        'photo', 'declaration', 'submitted_at'
    ]
    search_fields = ['name', 'email', 'regMobile', 'city']
    list_filter = ['gender', 'marital', 'city']
    actions = ['export_excel_with_images', 'export_excel_without_images', 'download_images_zip']

    def serial_number(self, obj):
        """Display serial number based on submitted_at timestamp"""
        all_ids = list(FortyPlusSammelan.objects.all().order_by('submitted_at').values_list('id', flat=True))
        try:
            position = all_ids.index(obj.id)
            return position + 1
        except ValueError:
            return 0

        sorted_queryset = list(queryset.order_by('-submitted_at'))
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for obj in sorted_queryset:
                if obj.photo:
                    try:
                        img_path = obj.photo.path
                        if os.path.exists(img_path):
                            serial_number = id_to_serial.get(obj.id, 0)
                            filename = f"{serial_number}_{obj.name.replace(' ', '_')}{os.path.splitext(img_path)[1]}"
                            zip_file.write(img_path, filename)
                    except Exception as e:
                        print(f"Error adding image to zip: {e}")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer.read(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=physical_form_images.zip'
        return response


@admin.register(SamstaGujaratRegistration)
class SamstaGujaratRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'payment_status_badge', 'serial_number', 'name', 'gender', 'dob', 'marital', 'disability', 'tob', 'birthPlace', 'city', 'country', 'visa',
        'height', 'weight', 'education', 'educationDetail', 'occupationCat', 'occupationDetails', 'salary', 'shani',
        'nadi', 'father', 'mother', 'fatherWp', 'motherWp', 'caste', 'gotra', 'kuldevi', 'siblings',
        'eating_habbits', 'alcohol', 'smoke', 'other_habbit', 'legal_case', 'locChoice', 'ageGap', 'eduChoice',
        'otherChoice', 'who', 'regMobile', 'resCat', 'hobbies', 'email', 'whatsapp', 'photo', 'declaration', 'submitted_at'
    )
    search_fields = (
        'name', 'city', 'email', 'whatsapp', 'father', 'mother', 'occupationDetails', 'caste', 'gotra', 'kuldevi',
        'siblings', 'educationDetail', 'regMobile', 'who'
    )
    list_filter = (
        'payment_status', 'gender', 'marital', 'city', 'education', 'occupationCat', 'submitted_at', 'country', 'visa', 'resCat', 'nadi'
    )
    readonly_fields = ('submitted_at',)
    ordering = ['-submitted_at']
    actions = [
        'mark_payment_success',
        'mark_payment_pending',
        'export_selected_to_excel',
        'export_selected_to_excel_with_images',
        'export_selected_to_excel_without_images',
        'download_images_zip',
    ]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('submitted_at')

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Serial No.'
    serial_number.admin_order_field = None

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def payment_status_badge(self, obj):
        status = obj.payment_status or 'pending'
        colors = {
            'pending': '#f59e0b',
            'paid': '#16a34a',
            'partial': '#3b82f6',
            'unpaid': '#ef4444',
            'conf_pay_pending': '#f97316',
            'paid_member': '#7c3aed',
            'cnr': '#475569',
            'cancelled_form': '#991b1b',
        }
        label = obj.get_payment_status_display() if hasattr(obj, 'get_payment_status_display') else status.title()
        color = colors.get(status, '#64748b')
        return format_html(
            '<span style="display:inline-block;padding:6px 12px;border-radius:999px;background:{};color:#fff;font-weight:700;font-size:12px;min-width:160px;text-align:center;">{}</span>',
            color,
            label,
        )
    payment_status_badge.short_description = 'Payment Status'


    @admin.action(description='Mark selected as Payment Success')
    def mark_payment_success(self, request, queryset):
        queryset.update(payment_status='paid')

    @admin.action(description='Mark selected as Pending')
    def mark_payment_pending(self, request, queryset):
        queryset.update(payment_status='pending')

    @admin.action(description='Download candidate images as ZIP')
    def download_images_zip(self, request, queryset):
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for obj in queryset:
                if hasattr(obj, 'photo') and obj.photo:
                    try:
                        img_path = obj.photo.path
                        if os.path.exists(img_path):
                            sr_number = self.serial_number(obj)
                            name = obj.name.replace(' ', '_') if hasattr(obj, 'name') else ''
                            dob = obj.dob.replace(' ', '_') if hasattr(obj, 'dob') else ''
                            filename = f"{sr_number}_{name}_{dob}{os.path.splitext(img_path)[1]}"
                            zip_file.write(img_path, f"samsta_gujarat_photos/{filename}")
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=samsta_gujarat_photos.zip'
        return response

    @admin.action(description='Export selected 39th Samasta Guj Sammelan Forms to Excel (with images)')
    def export_selected_to_excel_with_images(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '39th Samasta Guj Sammelan Forms'
        headers = [
            'Payment Status', 'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Photo', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        row_num = 2
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            payment_label = obj.get_payment_status_display() if hasattr(obj, 'get_payment_status_display') else (obj.payment_status or 'Pending')
            row = [
                payment_label, serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, '', obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ]
            ws.append(row)
            if getattr(obj, 'photo', None):
                try:
                    img_path = obj.photo.path
                    if os.path.exists(img_path):
                        pil_img = PILImage.open(img_path)
                        img_byte_arr = io.BytesIO()
                        pil_img.thumbnail((100, 100))
                        pil_img.save(img_byte_arr, format='PNG')
                        img_byte_arr.seek(0)
                        img = OpenpyxlImage(img_byte_arr)
                        img.width = 80
                        img.height = 80
                        img_col = headers.index('Photo') + 1
                        img.anchor = f"{get_column_letter(img_col)}{row_num}"
                        ws.add_image(img)
                        ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=samsta_gujarat_forms_with_images.xlsx'
        wb.save(response)
        return response


    @admin.action(description='Export selected 39th Samasta Guj Sammelan Forms to Excel (without images)')
    def export_selected_to_excel_without_images(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '39th Samasta Guj Sammelan Forms'
        headers = [
            'Payment Status', 'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            payment_label = obj.get_payment_status_display() if hasattr(obj, 'get_payment_status_display') else (obj.payment_status or 'Pending')
            ws.append([
                payment_label, serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=samsta_gujarat_forms_without_images.xlsx'
        wb.save(response)
        return response


    @admin.action(description='Export selected 39th Samasta Guj Sammelan Forms to Excel')
    def export_selected_to_excel(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '39th Samasta Guj Sammelan Forms'
        headers = [
            'Payment Status', 'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            payment_label = obj.get_payment_status_display() if hasattr(obj, 'get_payment_status_display') else (obj.payment_status or 'Pending')
            ws.append([
                payment_label, serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=samsta_gujarat_forms.xlsx'
        wb.save(response)
        return response



@admin.register(SaurasthraKutchSammelan)
class SaurasthraKutchSammelanAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'name', 'gender', 'dob', 'marital', 'disability', 'tob', 'birthPlace', 'city', 'country', 'visa', 'height', 'weight',
        'education', 'educationDetail', 'occupationCat', 'occupationDetails', 'salary', 'shani', 'nadi', 'father', 'mother',
        'fatherWp', 'motherWp', 'caste', 'gotra', 'kuldevi', 'siblings', 'eating_habbits', 'alcohol', 'smoke', 'other_habbit',
        'legal_case', 'locChoice', 'ageGap', 'eduChoice', 'otherChoice', 'who', 'regMobile', 'resCat', 'hobbies', 'email', 'whatsapp',
        'photo', 'declaration', 'submitted_at'
    ]
    search_fields = ['name', 'email', 'regMobile', 'city']
    list_filter = ['gender', 'marital', 'city', 'resCat']
    actions = ['export_excel_with_images', 'export_excel_without_images', 'download_images_zip']

    def serial_number(self, obj):
        """Display serial number based on submitted_at timestamp"""
        all_ids = list(SaurasthraKutchSammelan.objects.all().order_by('submitted_at').values_list('id', flat=True))
        try:
            position = all_ids.index(obj.id)
            return position + 1
        except ValueError:
            return 0

    @admin.action(description='Download selected images as ZIP')
    def download_images_zip(self, request, queryset):
        import os
        import zipfile
        from io import BytesIO
        from django.http import HttpResponse

        zip_buffer = BytesIO()
        # Use global serial number as in admin list
        all_ids = list(SaurasthraKutchSammelan.objects.all().order_by('submitted_at').values_list('id', flat=True))
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for obj in queryset.order_by('submitted_at'):
                if not obj.photo:
                    print(f"[DEBUG] Skipping {obj.name}: No photo attached.")
                    continue
                try:
                    img_path = obj.photo.path
                    if not os.path.exists(img_path):
                        print(f"[DEBUG] Skipping {obj.name}: File does not exist at {img_path}")
                        continue
                    try:
                        position = all_ids.index(obj.id)
                        serial_number = position + 1
                    except ValueError:
                        serial_number = 0
                    dob_str = obj.dob.replace(' ', '_').replace('/', '-').replace('\\', '-') if obj.dob else 'nodob'
                    filename = f"{serial_number}_{obj.name.replace(' ', '_')}_{dob_str}{os.path.splitext(img_path)[1]}"
                    print(f"[DEBUG] Adding file: {filename}")
                    zip_file.write(img_path, filename)
                except Exception as e:
                    print(f"[DEBUG] Error adding image for {obj.name}: {e}")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer.read(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=saurashtra_kutch_images.zip'
        return response

    @admin.action(description='Export selected to Excel with images')
    def export_excel_with_images(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Saurashtra Kutch Registrations"

        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital', 'Disability', 'Birth Time', 'Birth Place', 'City', 'Country', 'Visa',
            'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Type', 'Occupation Details', 'Monthly Income', 'Shani', 'Hobbies',
            'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra', 'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke',
            'Other Habit', 'Legal Case', 'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category',
            'Nadi', 'Email', 'WhatsApp', 'Photo', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        for i, width in enumerate([10, 20, 10, 15, 15, 15, 20, 15, 15, 15, 15, 10, 10, 15, 20, 15, 20, 15, 10, 20, 15, 15, 15, 15, 15, 15, 20, 15, 10, 10, 15, 15, 15, 15, 15, 15, 15, 15, 15, 20, 20, 20, 15, 20], 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset.order_by('submitted_at'):
            row = [
                self.serial_number(obj), obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country, obj.visa,
                obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails, obj.salary, obj.shani, obj.hobbies,
                obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra, obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke,
                obj.other_habbit, obj.legal_case, obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat,
                obj.nadi, obj.email, obj.whatsapp, '', obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ]
            ws.append(row)
            if obj.photo:
                try:
                    img_path = obj.photo.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"AT{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=saurashtra_kutch_with_images.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export selected to Excel without images')
    def export_excel_without_images(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Saurashtra Kutch Registrations"

        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital', 'Disability', 'Birth Time', 'Birth Place', 'City', 'Country', 'Visa',
            'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Type', 'Occupation Details', 'Monthly Income', 'Shani', 'Hobbies',
            'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra', 'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke',
            'Other Habit', 'Legal Case', 'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category',
            'Nadi', 'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)
        for i, width in enumerate([10, 20, 10, 15, 15, 15, 20, 15, 15, 15, 15, 10, 10, 15, 20, 15, 20, 15, 10, 20, 15, 15, 15, 15, 15, 15, 20, 15, 10, 10, 15, 15, 15, 15, 15, 15, 15, 15, 15, 20, 20, 20, 15, 20], 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        for obj in queryset.order_by('submitted_at'):
            row = [
                self.serial_number(obj), obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country, obj.visa,
                obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails, obj.salary, obj.shani, obj.hobbies,
                obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra, obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke,
                obj.other_habbit, obj.legal_case, obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat,
                obj.nadi, obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ]
            ws.append(row)

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=saurashtra_kutch_without_images.xlsx'
        wb.save(response)
        return response

# Register BookletLibrarySubmission in admin
@admin.register(BookletLibrarySubmission)
class BookletLibrarySubmissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'whatsapp', 'email', 'gender', 'dob', 'submitted_at')
    search_fields = ('name', 'city', 'whatsapp', 'email')
    list_filter = ('city', 'gender', 'submitted_at')
from .models import CourierBooklet35thBooking, BookletEbooklet40thBooking
from .models_picnic import PicnicRegistration
from django.utils.html import format_html
from .models_booklet_camp_adv import BookletCampAdvBooking

# Register CourierBooklet35thBooking in admin
@admin.register(CourierBooklet35thBooking)
class CourierBooklet35thBookingAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'whatsapp_number', 'email', 'girls_booklet_with', 'boys_booklet_with', 'total_amount', 'payment_screenshot_preview', 'created_at')
    list_filter = ['created_at', 'city', 'girls_booklet_with', 'boys_booklet_with']
    search_fields = ['name', 'city', 'whatsapp_number', 'email']
    readonly_fields = ['payment_screenshot_preview', 'created_at']
    actions = ['export_selected_to_excel']

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return mark_safe(f'<img src="{obj.payment_screenshot.url}" style="max-height: 100px; max-width: 100px;" />')
        return "-"
    payment_screenshot_preview.short_description = 'Payment Screenshot'

    @admin.action(description='Export selected bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Courier Booklet Bookings"

        headers = ['Name', 'City', 'WhatsApp Number', 'Email', 'Girls Booklet', 'Boys Booklet', 'Courier Address', 'Total Amount', 'Payment Screenshot', 'Created At']
        ws.append(headers)

        column_widths = [20, 20, 20, 30, 15, 15, 40, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.name,
                obj.city,
                obj.whatsapp_number,
                obj.email,
                'Yes' if obj.girls_booklet_with else 'No',
                'Yes' if obj.boys_booklet_with else 'No',
                obj.courier_address,
                obj.total_amount,
                '',  # Placeholder for image
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            # Embed payment screenshot image if available
            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(9)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        output = BytesIO()
        wb.save(output)
        output.seek(0)
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="Courier_Booklet_Bookings.xlsx"'
        return response


# Register 39th Booklet & E-Booklet Booking in Admin (Dedicated Backend)
@admin.register(BookletEbooklet40thBooking)
class BookletEbooklet40thBookingAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'city',
        'whatsapp_number',
        'email',
        'selected_booklets_display',
        'selected_ebooklets_display',
        'total_amount',
        'payment_screenshot_preview',
        'created_at'
    )
    list_filter = [
        'created_at',
        'city',
        'booklet_40_girls',
        'booklet_40_boys',
        'girls_booklet_with',
        'boys_booklet_with',
        'booklet_38_girls',
        'booklet_38_boys',
        'booklet_37_girls',
        'booklet_37_boys',
        'booklet_36_girls',
        'booklet_36_boys',
        'booklet_35_girls',
        'booklet_35_boys',
        'ebooklet_40_girls',
        'ebooklet_40_boys',
        'girls_ebooklet',
        'boys_ebooklet',
        'ebooklet_38_girls',
        'ebooklet_38_boys',
        'ebooklet_37_girls',
        'ebooklet_37_boys',
        'ebooklet_36_girls',
        'ebooklet_36_boys',
        'ebooklet_35_girls',
        'ebooklet_35_boys',
    ]
    search_fields = ['name', 'city', 'whatsapp_number', 'email', 'courier_address']
    readonly_fields = ['payment_screenshot_preview', 'created_at']
    actions = ['export_selected_to_excel']

    BOOKLET_MAP = [
        ('booklet_40_girls', '40th Girls (₹700)'),
        ('booklet_40_boys', '40th Boys (₹700)'),
        ('girls_booklet_with', '39th Girls (456 Biodata - ₹700)'),
        ('boys_booklet_with', '39th Boys (950 Biodata - ₹700)'),
        ('booklet_38_girls', '38th Doctor Girls (130 Biodata - ₹500)'),
        ('booklet_38_boys', '38th Doctor Boys (118 Biodata - ₹500)'),
        ('booklet_37_girls', '37th Mumbai Girls (108 Biodata - ₹500)'),
        ('booklet_37_boys', '37th Mumbai Boys (255 Biodata - ₹500)'),
        ('booklet_36_girls', '36th Saurashtra Girls (143 Biodata - ₹500)'),
        ('booklet_36_boys', '36th Saurashtra Boys (348 Biodata - ₹500)'),
        ('booklet_35_girls', '35th Divorce-Widow Girls (170 Biodata - ₹500)'),
        ('booklet_35_boys', '35th Divorce-Widow Boys (212 Biodata - ₹500)'),
    ]

    EBOOKLET_MAP = [
        ('ebooklet_40_girls', '40th Girls (₹300)'),
        ('ebooklet_40_boys', '40th Boys (₹300)'),
        ('girls_ebooklet', '39th Girls (456 Biodata - ₹300)'),
        ('boys_ebooklet', '39th Boys (950 Biodata - ₹300)'),
        ('ebooklet_38_girls', '38th Doctor Girls (130 Biodata - ₹300)'),
        ('ebooklet_38_boys', '38th Doctor Boys (118 Biodata - ₹300)'),
        ('ebooklet_37_girls', '37th Mumbai Girls (108 Biodata - ₹300)'),
        ('ebooklet_37_boys', '37th Mumbai Boys (255 Biodata - ₹300)'),
        ('ebooklet_36_girls', '36th Saurashtra Girls (143 Biodata - ₹300)'),
        ('ebooklet_36_boys', '36th Saurashtra Boys (348 Biodata - ₹300)'),
        ('ebooklet_35_girls', '35th Divorce-Widow Girls (170 Biodata - ₹300)'),
        ('ebooklet_35_boys', '35th Divorce-Widow Boys (212 Biodata - ₹300)'),
    ]

    def selected_booklets_display(self, obj):
        items = [label for field, label in self.BOOKLET_MAP if getattr(obj, field, False)]
        return ", ".join(items) if items else "-"
    selected_booklets_display.short_description = 'Selected Booklets'

    def selected_ebooklets_display(self, obj):
        items = [label for field, label in self.EBOOKLET_MAP if getattr(obj, field, False)]
        return ", ".join(items) if items else "-"
    selected_ebooklets_display.short_description = 'Selected E-Booklets'

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return mark_safe(f'<img src="{obj.payment_screenshot.url}" style="max-height: 100px; max-width: 100px; border-radius: 8px;" />')
        return "-"
    payment_screenshot_preview.short_description = 'Payment Screenshot'

    @admin.action(description='Export selected 39th Booklet & E-Booklet bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "40th Booklet Ebooklet"

        headers = [
            'Name', 'City', 'WhatsApp Number', 'Email',
            'Selected Booklets', 'Selected E-Booklets',
            'Delivery Address', 'Total Amount (₹)', 'Payment Screenshot', 'Created At'
        ]
        ws.append(headers)

        column_widths = [22, 18, 18, 28, 38, 38, 38, 16, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.name,
                obj.city,
                obj.whatsapp_number,
                obj.email,
                self.selected_booklets_display(obj),
                self.selected_ebooklets_display(obj),
                obj.courier_address or '',
                float(obj.total_amount),
                '',  # Image placeholder
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(9)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        output = BytesIO()
        wb.save(output)
        output.seek(0)
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="40th_Booklet_Ebooklet_Bookings.xlsx"'
        return response


# Register AdvancePassBooking in admin
@admin.register(AdvancePassBooking)
class AdvancePassBookingAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'city', 'attend_city', 'whatsapp_number', 'email',
        'entry_token_quantity', 'unlimited_buffet_quantity',
        'total_amount', 'payment_screenshot_preview', 'created_at'
    ]
    list_filter = ['attend_city', 'created_at']
    search_fields = ['name', 'city', 'whatsapp_number', 'email']
    readonly_fields = ['payment_screenshot', 'payment_screenshot_preview']

    actions = ['export_selected_to_excel']

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.payment_screenshot.url)
        return "-"
    payment_screenshot_preview.short_description = 'Payment Screenshot'

    @admin.action(description='Export selected advance pass bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        import requests
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Advance Pass Bookings"

        # Define headers
        headers = ['Name', 'City', 'Attend City', 'WhatsApp Number', 'Email', 'Entry Token Qty', 'Buffet Qty', 'Total Amount', 'Payment Screenshot', 'Created At']
        ws.append(headers)

        # Set column widths
        column_widths = [20, 20, 20, 30, 15, 15, 15, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.name,
                obj.city,
                obj.attend_city,
                obj.whatsapp_number,
                obj.email,
                obj.entry_token_quantity,
                obj.unlimited_buffet_quantity,
                obj.total_amount,
                '',  # Placeholder for image
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            # Embed payment screenshot image if available
            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(9)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=advance_pass_bookings.xlsx'
        wb.save(response)
        return response

# Register AdvanceEntryPassBooking in admin
@admin.register(AdvanceEntryPassBooking)
class AdvanceEntryPassBookingAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'is_verified', 'name', 'city', 'attend_city', 'whatsapp_number', 'email',
        'quantity', 'total_amount', 'payment_screenshot_preview', 'created_at'
    ]
    list_editable = ['is_verified']
    list_filter = ['is_verified', 'attend_city', 'created_at']
    search_fields = ['name', 'city', 'whatsapp_number', 'email']
    readonly_fields = ['payment_screenshot', 'payment_screenshot_preview', 'created_at']
    actions = ['mark_as_verified', 'mark_as_unverified', 'export_selected_to_excel']

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Sr. No.'

    @admin.action(description='Mark selected as Verified / Paid ✔')
    def mark_as_verified(self, request, queryset):
        rows_updated = queryset.update(is_verified=True)
        self.message_user(request, f"{rows_updated} entry pass booking(s) marked as Verified ✔")

    @admin.action(description='Mark selected as Pending / Unverified ✘')
    def mark_as_unverified(self, request, queryset):
        rows_updated = queryset.update(is_verified=False)
        self.message_user(request, f"{rows_updated} entry pass booking(s) marked as Unverified ✘")

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.payment_screenshot.url)
        return "-"
    payment_screenshot_preview.short_description = 'Payment Screenshot'

    @admin.action(description='Export selected entry pass bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Entry Pass Bookings"

        headers = ['Sr. No.', 'Verified Status', 'Name', 'City', 'Attend City', 'WhatsApp Number', 'Email', 'Quantity (Rs 50)', 'Total Amount', 'Payment Screenshot', 'Created At']
        ws.append(headers)

        column_widths = [10, 18, 20, 20, 20, 30, 15, 15, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        all_qs = self.get_queryset(request)
        pk_list = list(all_qs.values_list('pk', flat=True))

        row_num = 2
        for obj in queryset:
            verified_label = "VERIFIED ✔" if obj.is_verified else "PENDING ✘"
            try:
                sr_no = pk_list.index(obj.pk) + 1
            except ValueError:
                sr_no = '-'
            row = [
                sr_no,
                verified_label,
                obj.name,
                obj.city,
                obj.attend_city,
                obj.whatsapp_number,
                obj.email,
                obj.quantity,
                obj.total_amount,
                '',
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(10)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=advance_entry_pass_bookings.xlsx'
        wb.save(response)
        return response


# Register AdvanceBuffetLunchBooking in admin
@admin.register(AdvanceBuffetLunchBooking)
class AdvanceBuffetLunchBookingAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'is_verified', 'name', 'city', 'attend_city', 'whatsapp_number', 'email',
        'quantity', 'total_amount', 'payment_screenshot_preview', 'created_at'
    ]
    list_editable = ['is_verified']
    list_filter = ['is_verified', 'attend_city', 'created_at']
    search_fields = ['name', 'city', 'whatsapp_number', 'email']
    readonly_fields = ['payment_screenshot', 'payment_screenshot_preview', 'created_at']
    actions = ['mark_as_verified', 'mark_as_unverified', 'export_selected_to_excel']

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Sr. No.'

    @admin.action(description='Mark selected as Verified / Paid ✔')
    def mark_as_verified(self, request, queryset):
        rows_updated = queryset.update(is_verified=True)
        self.message_user(request, f"{rows_updated} buffet lunch booking(s) marked as Verified ✔")

    @admin.action(description='Mark selected as Pending / Unverified ✘')
    def mark_as_unverified(self, request, queryset):
        rows_updated = queryset.update(is_verified=False)
        self.message_user(request, f"{rows_updated} buffet lunch booking(s) marked as Unverified ✘")

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.payment_screenshot.url)
        return "-"
    payment_screenshot_preview.short_description = 'Payment Screenshot'

    @admin.action(description='Export selected buffet lunch bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Buffet Lunch Bookings"

        headers = ['Sr. No.', 'Verified Status', 'Name', 'City', 'Attend City', 'WhatsApp Number', 'Email', 'Quantity (Rs 200)', 'Total Amount', 'Payment Screenshot', 'Created At']
        ws.append(headers)

        column_widths = [10, 18, 20, 20, 20, 30, 15, 15, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        all_qs = self.get_queryset(request)
        pk_list = list(all_qs.values_list('pk', flat=True))

        row_num = 2
        for obj in queryset:
            verified_label = "VERIFIED ✔" if obj.is_verified else "PENDING ✘"
            try:
                sr_no = pk_list.index(obj.pk) + 1
            except ValueError:
                sr_no = '-'
            row = [
                sr_no,
                verified_label,
                obj.name,
                obj.city,
                obj.attend_city,
                obj.whatsapp_number,
                obj.email,
                obj.quantity,
                obj.total_amount,
                '',
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(10)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=advance_buffet_lunch_bookings.xlsx'
        wb.save(response)
        return response

from django.utils.html import format_html
# Import mark_safe at the top so it is available for all uses
from django.utils.safestring import mark_safe
# linebreaksbr is a template filter available in django.template.defaultfilters
from django.template.defaultfilters import linebreaksbr
from django.http import HttpResponseRedirect
from .models_business_directory import BusinessDirectoryEntry
from .models import SpotAdvanceBookletBooking, AdvanceBookletBooking, BncBnfApplication, GarbaPassRegistration, ParticipantRegistration, AudienceRegistration
from .models_booklet_camp_adv import BookletCampAdvBooking

# Register PicnicRegistration in admin
@admin.register(PicnicRegistration)
class PicnicRegistrationAdmin(admin.ModelAdmin):
    list_display = ['filler_name', 'contact_number', 'email_address', 'city', 'candidate_name', 'gender', 'relation', 'formatted_dob', 'persons', 'is_coming', 'submitted_at']
    list_filter = ['submitted_at', 'is_coming', 'gender']
    search_fields = ['filler_name', 'contact_number', 'email_address', 'candidate_name', 'city']
    readonly_fields = ['submitted_at', 'formatted_dob']
    
    fieldsets = (
        ('Filler Information', {
            'fields': ('filler_name', 'contact_number', 'email_address', 'city')
        }),
        ('Candidate Information', {
            'fields': ('candidate_name', 'gender', 'relation', 'dob')
        }),
        ('Picnic Details', {
            'fields': ('persons', 'is_coming')
        }),
        ('Meta', {
            'fields': ('submitted_at',),
            'classes': ('collapse',)
        }),
    )
    
    def formatted_dob(self, obj):
        return obj.dob.strftime('%d-%m-%Y') if obj.dob else '-'
    formatted_dob.short_description = 'Date of Birth'
    
    actions = ['export_selected_to_excel']
    
    @admin.action(description='Export selected picnic registrations to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from django.http import HttpResponse
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Picnic Registrations"
        
        # Define headers
        headers = ['Filler Name', 'Contact Number', 'City', 'Candidate Name', 'Gender', 'Relation', 'Date of Birth', 'Number of Persons', 'Is Coming', 'Submitted At']
        ws.append(headers)
        
        # Style header row
        from openpyxl.styles import Font, PatternFill
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF')
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        
        # Set column widths
        column_widths = [20, 20, 20, 20, 12, 15, 15, 15, 12, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width
        
        # Add data rows
        row_num = 2
        for obj in queryset:
            row = [
                obj.filler_name,
                obj.contact_number,
                obj.city,
                obj.candidate_name,
                obj.gender,
                obj.relation,
                obj.dob.strftime('%d-%m-%Y') if obj.dob else '',
                obj.persons,
                obj.is_coming,
                str(obj.submitted_at),
            ]
            ws.append(row)
            row_num += 1
        
        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=picnic_registrations.xlsx'
        wb.save(response)
        return response

# Register AdvanceBookletBooking in admin panel
@admin.register(AdvanceBookletBooking)
class AdvanceBookletBookingAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'whatsapp_number', 'email', 'girls_booklet_with', 'boys_booklet_with', 'total_amount', 'courier_address', 'payment_screenshot', 'created_at']
    search_fields = ['name', 'city', 'whatsapp_number', 'email']
    list_filter = ['created_at']
    readonly_fields = ['created_at']
from .models import SammelanPaymentForm
from .models import BirthdayFormSubmission, StorySubmission
from .models import DivorceSammelanForm

from django.utils.translation import gettext_lazy as _
from django.contrib.admin import SimpleListFilter
from openpyxl import Workbook
from django.shortcuts import get_object_or_404






















@admin.register(StorySubmission)
class StorySubmissionAdmin(admin.ModelAdmin):
    # Show all relevant fields for the happy story form in the list view so
    # admins can quickly see requested details.
    # Display order updated to follow requested sequence:
    # Boy Candidate Name, Boy Birth Date, Boy City, Girl Candidate Name, Girl Birth Date, Girl City, Who is filling, Mobile Number, WhatsApp Number, Relationship Status, Function Date, Message, Photos, Submitted At
    list_display = [
        'boy_name',
        'boy_birth_date',
        'boy_city',
        'girl_name',
        'girl_birth_date',
        'girl_city',
        'who_is_filling',
        'mobile_number',
        'whatsapp_number',
        'relationship_status',
        'function_date',
        'full_story',
        'image_preview',
        'submitted_at',
    ]
    readonly_fields = ['image_preview', 'submitted_at']
    search_fields = ['boy_name', 'girl_name', 'mobile_number', 'whatsapp_number', 'who_is_filling']
    list_filter = ['relationship_status', 'submitted_at']
    actions = ['export_as_excel', 'download_images_zip']
    # Make admin form fields explicit so the change form shows expected inputs (labels follow model verbose_name)
    fields = (
        'boy_name', 'boy_birth_date', 'boy_city',
        'girl_name', 'girl_birth_date', 'girl_city',
        'who_is_filling', 'mobile_number', 'whatsapp_number', 'relationship_status',
        'function_date', 'message', 'image', 'image_preview', 'submitted_at'
    )
    list_display_links = ('girl_name', 'boy_name')
    ordering = ('-submitted_at',)
    
    def full_story(self, obj):
        """Return the full story text (from `message` or legacy `details`) with line breaks preserved."""
        text = obj.message or ''
        if not text:
            return '-'
        return format_html('<div style="white-space:normal; max-width:900px;">{}</div>', linebreaksbr(text))
    full_story.short_description = 'Share Your Wedding Story'

    def image_preview(self, obj):
        if obj.image:
            return format_html('<a href="{}" target="_blank">{}</a>', obj.image.url, obj.image.name.split('/')[-1])
        return '-'
    image_preview.short_description = 'Image'

    @admin.action(description='Export selected as Excel')
    def export_as_excel(self, request, queryset):
        import openpyxl
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Story Submissions'

        # Include all fields shown in admin list_display and form
        headers = [
            'Boy Name', 'Boy Birth Date', 'Boy City',
            'Girl Name', 'Girl Birth Date', 'Girl City',
            'Who Is Filling', 'Mobile Number', 'WhatsApp Number',
            'Relationship Status', 'Function Date', 'Message', 'Image', 'Submitted At'
        ]
        ws.append(headers)

        for obj in queryset:
            row = [
                obj.boy_name or '',
                obj.boy_birth_date.strftime('%Y-%m-%d') if getattr(obj, 'boy_birth_date', None) else '',
                obj.boy_city or '',
                obj.girl_name or '',
                obj.girl_birth_date.strftime('%Y-%m-%d') if getattr(obj, 'girl_birth_date', None) else '',
                obj.girl_city or '',
                obj.who_is_filling or '',
                obj.mobile_number or '',
                obj.whatsapp_number or '',
                obj.relationship_status or '',
                obj.function_date.isoformat() if getattr(obj, 'function_date', None) else '',
                (obj.message or '')[:32767],  # Excel cell limit
                (obj.image.url if getattr(obj, 'image', None) else ''),
                obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if getattr(obj, 'submitted_at', None) else ''
            ]
            ws.append(row)

        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=story_submissions.xlsx'
        wb.save(response)
        return response
    export_as_excel.short_description = 'Export selected as Excel'

    @admin.action(description='Download images as ZIP')
    def download_images_zip(self, request, queryset):
        import io, zipfile, os
        from django.http import HttpResponse
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for obj in queryset:
                if obj.image:
                    try:
                        img_path = obj.image.path
                        if os.path.exists(img_path):
                            zip_file.write(img_path, f"story_images/{os.path.basename(img_path)}")
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=story_images.zip'
        return response
    download_images_zip.short_description = 'Download images as ZIP'

    


# As an extra safety, ensure the model is registered even if decorators changed or reloads
try:
    from .models import StorySubmission as _StorySubmission
    if _StorySubmission not in admin.site._registry:
        admin.site.register(_StorySubmission, StorySubmissionAdmin)
except Exception:
    # If registration fails (already registered or import error), ignore silently
    pass


@admin.register(GarbaPassRegistration)
class GarbaPassRegistrationAdmin(admin.ModelAdmin):
    actions = ['export_selected_to_excel', 'export_payment_screenshots_zip']

    def passes_display(self, obj):
        if obj.passes:
            passes_list = []
            for p in obj.passes:
                passes_list.append(f"{p.get('type', '')} x{p.get('quantity', 0)} (₹{p.get('amount', 0)})")
            return ", ".join(passes_list)
        return "No passes"
    passes_display.short_description = "Category of Passes"

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height:80px; max-width:120px; border-radius:8px;" />', obj.payment_screenshot.url)
        return "No screenshot"

    payment_screenshot_preview.short_description = "Upload Payment Screenshot"

    @admin.action(description='Export selected garba pass registrations to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        import requests
        from PIL import Image as PILImage
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Garba Pass Registrations"

        # Define headers
        headers = [
            'Full Name', 'Date of Birth', 'Residence City', 'WhatsApp Number',
            'Passes', 'Subtotal (₹)', 'Created At', 'Payment Screenshot'
        ]
        ws.append(headers)

        # Set column widths
        column_widths = [25, 20, 25, 20, 30, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            # Format passes information
            passes_info = ""
            if obj.passes:
                passes_list = []
                for p in obj.passes:
                    passes_list.append(f"{p.get('type', '')} x{p.get('quantity', 0)} (₹{p.get('amount', 0)})")
                passes_info = ", ".join(passes_list)

            row = [
                obj.full_name,
                obj.date_of_birth,
                obj.residence_city,
                obj.whatsapp_number,
                passes_info,
                obj.subtotal,
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
                '',  # Placeholder for image
            ]
            ws.append(row)

            # Embed payment screenshot image if available
            if obj.payment_screenshot:
                try:
                    img_url = obj.payment_screenshot.url
                    if img_url.startswith('/'):
                        base_url = 'https://bhudevnetwork.pythonanywhere.com/'  # Replace with your actual domain or base URL
                        img_url = base_url + img_url
                    response_img = requests.get(img_url)
                    response_img.raise_for_status()
                    img_data = BytesIO(response_img.content)
                    pil_img = PILImage.open(img_data)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(8)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=garba_pass_registrations.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export payment screenshots of selected garba registrations as ZIP')
    def export_payment_screenshots_zip(self, request, queryset):
        import zipfile
        import os
        from io import BytesIO
        import re

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for obj in queryset:
                if obj.payment_screenshot:
                    try:
                        img_path = obj.payment_screenshot.path
                        ext = os.path.splitext(img_path)[1].lower()
                        if os.path.exists(img_path):
                            # Sanitize name and whatsapp number for filename
                            safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', obj.full_name.strip())
                            safe_whatsapp = re.sub(r'[^0-9]', '', obj.whatsapp_number)
                            filename = f"{safe_name}_{safe_whatsapp}{ext}"
                            with open(img_path, 'rb') as img_file:
                                img_data = img_file.read()
                            zip_file.writestr(filename, img_data)
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=garba_pass_payment_screenshots.zip'
        return response

    list_display = ['full_name', 'date_of_birth', 'residence_city', 'whatsapp_number', 'passes_display', 'subtotal', 'payment_screenshot_preview', 'created_at']
    search_fields = ['full_name', 'whatsapp_number', 'residence_city']


@admin.register(BirthdayFormSubmission)
class BirthdayFormSubmissionAdmin(admin.ModelAdmin):
    list_display = ['candidate_name', 'birth_date', 'mobile_1', 'mobile_2', 'mobile_3', 'city', 'created_at']
    search_fields = ['candidate_name', 'mobile_1', 'mobile_2', 'mobile_3', 'city']
    readonly_fields = ['created_at']
    actions = ['export_selected_birthday_to_excel']

    @admin.action(description='Export selected birthday submissions to Excel')
    def export_selected_birthday_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Birthday Submissions'

        headers = ['ID', 'Candidate Name', 'Birth Date', 'Mobile 1', 'Mobile 2', 'Mobile 3', 'City', 'Submitted At']
        for col_num, header in enumerate(headers, 1):
            ws.cell(row=1, column=col_num, value=header)

        for row_num, obj in enumerate(queryset, start=2):
            ws.cell(row=row_num, column=1, value=obj.id)
            ws.cell(row=row_num, column=2, value=obj.candidate_name)
            ws.cell(row=row_num, column=3, value=obj.birth_date.strftime('%Y-%m-%d') if obj.birth_date else '')
            ws.cell(row=row_num, column=4, value=obj.mobile_1)
            ws.cell(row=row_num, column=5, value=obj.mobile_2 or '')
            ws.cell(row=row_num, column=6, value=obj.mobile_3 or '')
            ws.cell(row=row_num, column=7, value=obj.city or '')
            ws.cell(row=row_num, column=8, value=obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '')

        # Auto-size columns (simple heuristic)
        for i, column_cells in enumerate(ws.columns, 1):
            max_length = 0
            for cell in column_cells:
                try:
                    if cell.value and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except Exception:
                    pass
            ws.column_dimensions[get_column_letter(i)].width = min(max_length + 2, 50)

        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=birthday_submissions.xlsx'
        wb.save(response)
        return response

@admin.register(AudienceRegistration)
class AudienceRegistrationAdmin(admin.ModelAdmin):
    actions = ['export_selected_to_excel', 'export_payment_screenshots_zip']

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height:80px; max-width:120px; border-radius:8px;" />', obj.payment_screenshot.url)
        return "No screenshot"

    payment_screenshot_preview.short_description = "Payment Screenshot"

    def full_name_display(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    
    full_name_display.short_description = "Full Name"

    @admin.action(description='Export selected audience registrations to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        import requests
        from PIL import Image as PILImage
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Audience Registrations"

        # Define headers
        headers = [
            'First Name', 'Last Name', 'Email', 'Phone Number',
            'Ticket Quantity', 'Total Amount (₹)', 'Created At', 'Payment Screenshot'
        ]
        ws.append(headers)

        # Set column widths
        column_widths = [20, 20, 30, 20, 15, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.first_name,
                obj.last_name,
                obj.email,
                obj.phone_number,
                obj.ticket_quantity,
                float(obj.total_amount),
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
                '',  # Placeholder for image
            ]
            ws.append(row)

            # Embed payment screenshot image if available
            if obj.payment_screenshot:
                try:
                    img_url = obj.payment_screenshot.url
                    if img_url.startswith('/'):
                        base_url = 'https://bhudevnetwork.pythonanywhere.com/'  # Replace with your actual domain or base URL
                        img_url = base_url + img_url
                    response_img = requests.get(img_url)
                    response_img.raise_for_status()
                    img_data = BytesIO(response_img.content)
                    pil_img = PILImage.open(img_data)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(8)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=audience_registrations.xlsx'

        # Save workbook to response
        wb.save(response)
        return response

    @admin.action(description='Export payment screenshots of selected audience registrations as ZIP')
    def export_payment_screenshots_zip(self, request, queryset):
        import zipfile
        import os
        from io import BytesIO
        import re

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for obj in queryset:
                if obj.payment_screenshot:
                    try:
                        img_path = obj.payment_screenshot.path
                        ext = os.path.splitext(img_path)[1].lower()
                        if os.path.exists(img_path):
                            # Sanitize name and phone number for filename
                            safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', f"{obj.first_name}_{obj.last_name}".strip())
                            safe_phone = re.sub(r'[^0-9]', '', obj.phone_number)
                            filename = f"{safe_name}_{safe_phone}{ext}"
                            with open(img_path, 'rb') as img_file:
                                img_data = img_file.read()
                            zip_file.writestr(filename, img_data)
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=audience_payment_screenshots.zip'
        return response

    list_display = ['full_name_display', 'email', 'phone_number', 'ticket_quantity', 'total_amount', 'payment_screenshot_preview', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'phone_number']
    list_filter = ['ticket_quantity', 'created_at']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

# Register BNCF Application model for admin panel
@admin.register(BncBnfApplication)
class BncBnfApplicationAdmin(admin.ModelAdmin):
    def desication_time_for_work(self, obj):
        return obj.dedication_time
    desication_time_for_work.short_description = 'Desication Time For Work'

    list_display = ['full_name', 'gender', 'date_of_birth', 'marriage_status', 'whatsapp_number', 'phone_number', 'education', 'occupation', 'desication_time_for_work', 'current_city', 'area_name', 'home_address']
    search_fields = ['full_name', 'whatsapp_number', 'phone_number', 'current_city', 'area_name']
from .models_astrology import AstrologyFormSubmission

@admin.register(SpotAdvanceBookletBooking)
class SpotAdvanceBookletBookingAdmin(admin.ModelAdmin):
    actions = ['export_selected_to_excel', 'export_payment_screenshots_zip']

    @admin.action(description='Export selected spot advance booklet bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        import requests
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Spot Advance Booklet Bookings"

        # Define headers
        headers = [
            'Name', 'City', 'Whatsapp Number', 'Email',
            'Saurashtra Booklet', 'Gujarat Girls Booklet', 'Gujarat Boys Booklet',
            'NRI Booklet', 'Mumbai Booklet', 'Divorce/Widow Booklet',
            'Booklet Camp City', 'Candidate Name & DOB',
            'Total Amount', 'Created At', 'Payment Screenshot'
        ]
        ws.append(headers)

        # Set column widths
        column_widths = [20, 20, 20, 30, 20, 20, 20, 20, 20, 20, 20, 30, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.name,
                obj.city,
                obj.whatsapp_number,
                obj.email,
                obj.saurashtra_booklet,
                obj.gujarat_girls_booklet,
                obj.gujarat_boys_booklet,
                obj.nri_booklet,
                obj.mumbai_booklet,
                obj.divorce_widow_booklet,
                obj.booklet_camp_city,
                obj.candidate_name_dob,
                obj.total_amount,
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
                '',  # Placeholder for image
            ]
            ws.append(row)

            # Embed payment screenshot image if available
            if hasattr(obj, 'payment_screenshot') and obj.payment_screenshot:
                try:
                    img_url = obj.payment_screenshot.url
                    if img_url.startswith('/'):
                        base_url = 'https://bhudevnetwork.pythonanywhere.com/'  # Replace with your actual domain or base URL
                        img_url = base_url + img_url
                    response_img = requests.get(img_url)
                    response_img.raise_for_status()
                    img_data = BytesIO(response_img.content)
                    pil_img = PILImage.open(img_data)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(15)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=spot_advance_booklet_bookings.xlsx'

        # Save workbook to response
        wb.save(response)
        return response

    @admin.action(description='Export payment screenshots of selected spot advance booklet bookings as ZIP')
    def export_payment_screenshots_zip(self, request, queryset):
        import zipfile
        import os
        from io import BytesIO
        import re

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for obj in queryset:
                if hasattr(obj, 'payment_screenshot') and obj.payment_screenshot:
                    try:
                        img_path = obj.payment_screenshot.path
                        ext = os.path.splitext(img_path)[1].lower()
                        if os.path.exists(img_path):
                            # Sanitize name and whatsapp number for filename
                            safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', obj.name.strip())
                            safe_whatsapp = re.sub(r'[^0-9]', '', obj.whatsapp_number)
                            filename = f"{safe_name}_{safe_whatsapp}{ext}"
                            with open(img_path, 'rb') as img_file:
                                img_data = img_file.read()
                            zip_file.writestr(filename, img_data)
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=spot_advance_booklet_payment_screenshots.zip'
        return response
    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height:80px; max-width:120px; border-radius:8px;" />', obj.payment_screenshot.url)
        return "No screenshot uploaded"

    payment_screenshot_preview.short_description = "Payment Screenshot"

    list_display = [
        'name', 'city', 'whatsapp_number', 'email',
        'saurashtra_booklet', 'gujarat_girls_booklet', 'gujarat_boys_booklet',
        'nri_booklet', 'mumbai_booklet', 'divorce_widow_booklet',
        'booklet_camp_city', 'candidate_name_dob',
        'total_amount', 'created_at', 'payment_screenshot_preview'
    ]
    list_filter = [
        'saurashtra_booklet', 'gujarat_girls_booklet', 'gujarat_boys_booklet',
        'nri_booklet', 'mumbai_booklet', 'divorce_widow_booklet',
        'booklet_camp_city', 'created_at'
    ]
    search_fields = ['name', 'city', 'whatsapp_number', 'email', 'booklet_camp_city', 'candidate_name_dob']
from .models import ZoomRegistration
import io
import zipfile
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
@admin.register(BusinessDirectoryEntry)
class BusinessDirectoryEntryAdmin(admin.ModelAdmin):
    def ownerPhoto_preview(self, obj):
        if hasattr(obj, 'ownerPhoto') and obj.ownerPhoto:
            return format_html(
                '<img src="{}" style="max-height:80px; max-width:120px; border-radius:8px;" /><br>'
                '<a href="{}" download style="color: #007bff; text-decoration: underline;">Download Owner Photo</a>',
                obj.ownerPhoto.url, obj.ownerPhoto.url
            )
        return "No owner photo uploaded"

    list_display = [
        'businessName', 'ownerName', 'services', 'service_locations', 'address',
        'phone', 'whatsapp', 'email', 'website',
        'logo_preview', 'ownerPhoto_preview', 'created_at', 'updated_at'
    ]
    search_fields = ('businessName', 'ownerName', 'phone', 'email')
    readonly_fields = ('logo_preview', 'ownerPhoto_preview')
    fields = (
        'businessName', 'ownerName', 'services', 'service_locations', 'address',
        'phone', 'whatsapp', 'email', 'website',
        'logo', 'logo_preview', 'ownerPhoto', 'ownerPhoto_preview'
    )

    actions = ['export_as_excel', 'download_images_zip']

    def logo_preview(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" style="max-height:80px; max-width:120px; border-radius:8px;" /><br>'
                '<a href="{}" download style="color: #007bff; text-decoration: underline;">Download Logo</a>',
                obj.logo.url, obj.logo.url
            )
        return "No logo uploaded"

    def export_as_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Business Directory"
        headers = [
            'Business Name', 'Owner Name', 'Services', 'Service Locations', 'Address',
            'Phone', 'Whatsapp', 'Email', 'Website', 'Logo', 'Owner Photo', 'Created At', 'Updated At'
        ]
        ws.append(headers)

        # Set column widths for better image display
        col_widths = [20, 20, 30, 25, 30, 15, 15, 25, 25, 15, 15, 20, 20]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            ws.append([
                obj.businessName, obj.ownerName, obj.services, obj.service_locations, obj.address,
                obj.phone, obj.whatsapp, obj.email, obj.website,
                '',  # Placeholder for logo image
                '',  # Placeholder for owner photo image
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
                obj.updated_at.strftime('%Y-%m-%d %H:%M:%S') if obj.updated_at else ''
            ])

            # Embed logo image if available
            if obj.logo:
                try:
                    img_path = obj.logo.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(10)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass

            # Embed owner photo image if available
            if obj.ownerPhoto:
                try:
                    img_path = obj.ownerPhoto.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(11)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass

            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=business_directory.xlsx'
        wb.save(response)
        return response
    export_as_excel.short_description = "Export selected as Excel"

    def download_images_zip(self, request, queryset):
        import io
        import zipfile
        from django.http import HttpResponse
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zip_file:
            for obj in queryset:
                if obj.logo:
                    logo_path = obj.logo.path
                    zip_file.write(logo_path, f"logos/{obj.logo.name.split('/')[-1]}")
                if obj.ownerPhoto:
                    owner_path = obj.ownerPhoto.path
                    zip_file.write(owner_path, f"owner_photos/{obj.ownerPhoto.name.split('/')[-1]}")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type="application/zip")
        response['Content-Disposition'] = 'attachment; filename=business_directory_images.zip'
        return response
    download_images_zip.short_description = "Download images as ZIP"




@admin.action(description='Export selected astrology form submissions to Excel')
def export_selected_astrology_to_excel(modeladmin, request, queryset):
    import openpyxl
    from openpyxl.utils import get_column_letter
    from django.http import HttpResponse

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Astrology Form Submissions"

    headers = ['Name', 'Whatsapp', 'City', 'Candidate Name', 'Candidate DOB', 'Candidate Birth Time', 'Candidate Birth Place', 'Description', 'Submitted At']
    ws.append(headers)

    column_widths = [20, 20, 20, 25, 20, 20, 25, 50, 20]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    for obj in queryset:
        row = [
            obj.name,
            obj.whatsapp,
            obj.city,
            obj.candidateName,
            obj.candidateDOB,
            obj.candidateBirthTime,

            obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else '',
        ]
        ws.append(row)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = 'attachment; filename=astrology_form_submissions.xlsx'
    wb.save(response)
    return response

@admin.register(AstrologyFormSubmission)
class AstrologyFormSubmissionAdmin(admin.ModelAdmin):
    list_display = ['name', 'whatsapp', 'city', 'candidateName', 'candidateDOB', 'candidateBirthTime', 'candidateBirthPlace', 'description', 'submitted_at']
    search_fields = ['name', 'whatsapp', 'city', 'candidateName', 'candidateDOB', 'candidateBirthTime', 'candidateBirthPlace']
    readonly_fields = ['submitted_at']
    actions = [export_selected_astrology_to_excel]

@admin.register(ZoomRegistration)
class ZoomRegistrationAdmin(admin.ModelAdmin):
    list_display = ['name', 'whatsapp', 'city', 'submitted_at', 'download_link', 'screenshot_preview']
    readonly_fields = ['download_link', 'screenshot_preview']  # show on detail page
    search_fields = ['name', 'whatsapp', 'city']  # Added search fields for admin search functionality
    actions = ['export_as_excel', 'download_screenshots_zip']

    def download_screenshots_zip(self, request, queryset):
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for obj in queryset:
                if obj.screenshot:
                    file_path = obj.screenshot.path
                    file_name = obj.screenshot.name.split('/')[-1]
                    with open(file_path, 'rb') as f:
                        zip_file.writestr(file_name, f.read())
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=payment_screenshots.zip'
        return response

    download_screenshots_zip.short_description = "Download Selected Screenshots as ZIP"

    def download_link(self, obj):
        if obj.screenshot:
            return format_html(
                '<a href="{}" download target="_blank">Download Screenshot</a>',
                obj.screenshot.url
            )
        return "-"
    download_link.short_description = "Payment Screenshot"

    def screenshot_preview(self, obj):
        if obj.screenshot:
            return format_html('<img src="{}" width="100"/>', obj.screenshot.url)
        return "-"
    screenshot_preview.short_description = "Preview"

    def export_as_excel(self, request, queryset):
        import requests
        from PIL import Image as PILImage
        from io import BytesIO
        import logging
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Zoom Registrations"

        # Define the headers
        headers = ['Name', 'WhatsApp', 'City', 'Screenshot', 'Submitted At']
        ws.append(headers)

        row_num = 2
        for obj in queryset:
            ws.append([
                obj.name,
                obj.whatsapp,
                obj.city,
                '',  # Placeholder for image
                obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])

            # Embed screenshot image if available
            if obj.screenshot:
                try:
                    img_url = obj.screenshot.url
                    if img_url.startswith('/'):
                        base_url = 'https://bhudevnetwork.pythonanywhere.com/'  # Replace with your actual domain or base URL
                        img_url = base_url + img_url
                    response_img = requests.get(img_url)
                    response_img.raise_for_status()
                    img_data = BytesIO(response_img.content)
                    pil_img = PILImage.open(img_data)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(4)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    logging.error(f"Failed to embed image in Excel export for ZoomRegistration id {obj.id}: {e}")
            row_num += 1

        # Set column widths (optional)
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 25

        # Create response
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=zoom_registrations.xlsx'
        wb.save(response)
        return response

    export_as_excel.short_description = "Export Selected to Excel"


from django.contrib import admin
from .models_technical_support import TechnicalSupportRequest, SupportAttachment

class TechnicalSupportRequestAdmin(admin.ModelAdmin):
    actions = ['export_selected_to_excel']

    list_display = ('first_name', 'last_name', 'city', 'phone', 'whatsapp_number', 'category', 'description', 'image_preview', 'created_at')
    fields = ('first_name', 'last_name', 'city', 'phone', 'whatsapp_number', 'category', 'description', 'created_at', 'image_preview')
    readonly_fields = ('created_at', 'image_preview')

    @admin.action(description='Export selected technical support requests to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        import requests
        from PIL import Image as PILImage
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Technical Support Requests"

        # Define headers
        headers = [
            'First Name', 'Last Name', 'City', 'Phone', 'WhatsApp Number',
            'Category', 'Description', 'Created At', 'Attachments'
        ]
        ws.append(headers)

        # Set column widths
        column_widths = [20, 20, 20, 20, 20, 20, 50, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.first_name,
                obj.last_name,
                obj.city,
                obj.phone,
                obj.whatsapp_number,
                obj.get_category_display(),  # Display the choice label
                obj.description,
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
                '',  # Placeholder for image
            ]
            ws.append(row)

            # Embed first image attachment if available
            attachments = obj.attachments.all()
            image_embedded = False
            for attachment in attachments:
                if attachment.file.url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                    try:
                        img_url = attachment.file.url
                        if img_url.startswith('/'):
                            base_url = 'https://bhudevnetwork.pythonanywhere.com/'  # Replace with your actual domain or base URL
                            img_url = base_url + img_url
                        response_img = requests.get(img_url)
                        response_img.raise_for_status()
                        img_data = BytesIO(response_img.content)
                        pil_img = PILImage.open(img_data)
                        img_byte_arr = BytesIO()
                        pil_img.save(img_byte_arr, format='PNG')
                        img_byte_arr.seek(0)
                        img = OpenpyxlImage(img_byte_arr)
                        img.width = 80
                        img.height = 80
                        img.anchor = f"{get_column_letter(9)}{row_num}"
                        ws.add_image(img)
                        ws.row_dimensions[row_num].height = 60
                        image_embedded = True
                        break  # Embed only the first image
                    except Exception:
                        pass
            if not image_embedded:
                # If no image, put text
                ws.cell(row=row_num, column=9).value = 'No images' if not attachments else 'Non-image attachments'

            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=technical_support_requests.xlsx'

        # Save workbook to response
        wb.save(response)
        return response

    def image_preview(self, obj):
        attachments = obj.attachments.all()
        if attachments:
            previews = []
            for a in attachments:
                if a.file.url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                    previews.append(f'<img src="{a.file.url}" style="max-width:80px;max-height:80px;border-radius:8px;margin-right:8px;" />')
                else:
                    previews.append(f'<a href="{a.file.url}" target="_blank">{a.filename}</a>')
            return mark_safe(''.join(previews))
        return "No images"
    image_preview.short_description = "Images"

admin.site.register(TechnicalSupportRequest, TechnicalSupportRequestAdmin)
admin.site.register(SupportAttachment)
from .admin_karmkand_directory import *


@admin.register(ParticipantRegistration)
class ParticipantRegistrationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone_number', 'events_display', 'subtotal', 'payment_screenshot_thumb', 'submission_time']
    list_filter = ['submission_time', 'subtotal']
    search_fields = ['first_name', 'last_name', 'email', 'phone_number']
    readonly_fields = ['submission_time', 'subtotal']
    ordering = ['-submission_time']
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        ('Event Details', {
            'fields': ('events', 'subtotal')
        }),
        ('Payment', {
            'fields': ('payment_screenshot', 'payment_screenshot_thumb')
        }),
        ('Metadata', {
            'fields': ('submission_time',),
            'classes': ('collapse',)
        }),
    )

    def payment_screenshot_thumb(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" width="80" height="80" style="object-fit:cover; border-radius:6px; border:1px solid #ccc;" />', obj.payment_screenshot.url)
        return "No Image"
    payment_screenshot_thumb.short_description = 'Payment Screenshot'
    payment_screenshot_thumb.allow_tags = True
    
    def events_display(self, obj):
        """Display events as a formatted string"""
        if isinstance(obj.events, list):
            return ", ".join(obj.events)
        return str(obj.events)
    events_display.short_description = 'Selected Events'
    
    def full_name(self, obj):
        """Display full name"""
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Full Name'
    
    # Add export functionality
    actions = ['export_to_excel']
    
    def export_to_excel(self, request, queryset):
        """Export selected participant registrations to Excel"""
        from django.http import HttpResponse
        import openpyxl
        from openpyxl.utils import get_column_letter
        
        # Create workbook and worksheet
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Participant Registrations"
        
        # Headers
        headers = [
            'ID', 'First Name', 'Last Name', 'Email', 'Phone Number', 
            'Events', 'Subtotal (Rs)', 'Registration Date', 'Payment Screenshot'
        ]

        for col_num, header in enumerate(headers, 1):
            col_letter = get_column_letter(col_num)
            ws[f'{col_letter}1'] = header
            ws[f'{col_letter}1'].font = openpyxl.styles.Font(bold=True)

        from openpyxl.drawing.image import Image as XLImage
        import os
        from django.conf import settings

        # Data rows
        for row_num, participant in enumerate(queryset, 2):
            ws[f'A{row_num}'] = participant.id
            ws[f'B{row_num}'] = participant.first_name
            ws[f'C{row_num}'] = participant.last_name
            ws[f'D{row_num}'] = participant.email
            ws[f'E{row_num}'] = participant.phone_number
            ws[f'F{row_num}'] = participant.events_display
            ws[f'G{row_num}'] = float(participant.subtotal)
            ws[f'H{row_num}'] = participant.submission_time.strftime('%Y-%m-%d %H:%M:%S')

            # Embed image if exists
            if participant.payment_screenshot:
                img_path = participant.payment_screenshot.path
                if os.path.exists(img_path):
                    img = XLImage(img_path)
                    img.width = 80
                    img.height = 80
                    cell = f'I{row_num}'
                    ws.add_image(img, cell)
                    ws.row_dimensions[row_num].height = 60
                else:
                    ws[f'I{row_num}'] = participant.payment_screenshot.url
            else:
                ws[f'I{row_num}'] = ''
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Create response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="participant_registrations.xlsx"'
        
        wb.save(response)
        return response
    
    export_to_excel.short_description = "Export selected participants to Excel"


# 34th Sammelan Payment Form Admin
@admin.register(SammelanPaymentForm)
class SammelanPaymentFormAdmin(admin.ModelAdmin):
    list_display = ['name', 'date_of_birth', 'mobile_number', 'marital_status', 'booklet_delivery_option', 'delivery_address', 'area_pincode', 'payment_screenshot_preview', 'created_at']
    search_fields = ['name', 'mobile_number', 'marital_status', 'area_pincode']
    list_filter = ['created_at', 'booklet_delivery_option']
    readonly_fields = ['created_at', 'payment_screenshot_preview', 'qr_code_preview']
    fieldsets = (
        ('Personal Information', {
            'fields': ('name', 'date_of_birth', 'mobile_number', 'marital_status')
        }),
        ('Delivery Options', {
            'fields': ('booklet_delivery_option', 'delivery_address', 'area_pincode')
        }),
        ('Payment Details', {
            'fields': ('qr_code_image', 'qr_code_preview', 'payment_screenshot', 'payment_screenshot_preview')
        }),
        ('Metadata', {
            'fields': ('created_at',)
        }),
    )
    
    actions = ['export_sammelan_payment_to_excel']
    
    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html('<img src="{}" style="max-height:100px; max-width:150px; border-radius:8px;" />', obj.payment_screenshot.url)
        return "No screenshot"
    
    payment_screenshot_preview.short_description = "Payment Screenshot"
    
    def qr_code_preview(self, obj):
        if obj.qr_code_image:
            return format_html('<img src="{}" style="max-height:100px; max-width:150px; border-radius:8px;" />', obj.qr_code_image.url)
        return "No QR code"
    
    qr_code_preview.short_description = "QR Code"
    
    @admin.action(description='Export selected 34th Sammelan payments to Excel')
    def export_sammelan_payment_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "34th Sammelan Payment"

        # Define headers
        headers = ['Name', 'Date of Birth', 'Mobile Number', 'Marital Status', 'Delivery Option', 'Delivery Address', 'Area Pincode', 'Payment Screenshot', 'Submitted Date']
        ws.append(headers)

        # Set column widths
        column_widths = [25, 15, 15, 20, 20, 30, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        row_num = 2
        for obj in queryset:
            row = [
                obj.name,
                obj.date_of_birth,
                obj.mobile_number,
                obj.marital_status,
                obj.get_booklet_delivery_option_display(),
                obj.delivery_address,
                obj.area_pincode,
                obj.payment_screenshot.url if obj.payment_screenshot else '',
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)
            row_num += 1

        # Prepare response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=34th_sammelan_payment.xlsx'
        wb.save(response)
        return response

from .models import StageRegistration

@admin.register(StageRegistration)
class StageRegistrationAdmin(admin.ModelAdmin):
    list_display = [
        'name_of_candidate', 'gender', 'dob', 'current_city', 'whatsapp_number'
    ]
    search_fields = ['name_of_candidate', 'current_city', 'whatsapp_number']
    list_filter = ['gender', 'current_city']
    actions = ['export_selected_to_excel']

    @admin.action(description='Export selected Stage Registrations to Excel')
    def export_selected_to_excel(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Stage Registrations"
        headers = ['Full Name', 'Gender', 'Date Of Birth', 'Current City', 'WhatsApp Number']
        ws.append(headers)
        for obj in queryset:
            ws.append([
                obj.name_of_candidate,
                obj.gender,
                obj.dob,
                obj.current_city,
                obj.whatsapp_number
            ])
        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=stage_registrations.xlsx'
        wb.save(response)
        return response


@admin.register(DivorceSammelanForm)
class DivorceSammelanFormAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'name', 'gender', 'dob', 'marital', 'disability', 'tob', 'birthPlace', 'city', 'country',
        'visa', 'height', 'weight', 'education', 'educationDetail', 'occupationCat', 'occupationDetails',
        'salary', 'shani', 'hobbies', 'father', 'mother', 'fatherWp', 'motherWp', 'caste', 'gotra',
        'kuldevi', 'siblings', 'eating_habbits', 'alcohol', 'smoke', 'other_habbit', 'legal_case',
        'locChoice', 'ageGap', 'eduChoice', 'otherChoice', 'who', 'regMobile', 'resCat', 'nadi',
        'email', 'whatsapp', 'photo', 'declaration', 'submitted_at'
    ]

    def get_queryset(self, request):
        # Always order by submitted_at ascending for serial number stability
        qs = super().get_queryset(request)
        return qs.order_by('submitted_at')

    def serial_number(self, obj):
        # Get the queryset for the current changelist (with filters/search applied)
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        # Get the list of primary keys in the current queryset
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            # Serial number is 1-based index in the queryset
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Serial No.'
    serial_number.admin_order_field = None

    def get_changelist_instance(self, request):
        # Store request for use in serial_number
        self.admin_view_request = request
        return super().get_changelist_instance(request)
    search_fields = ['name', 'city', 'country', 'email', 'regMobile']
    list_filter = ['gender', 'marital', 'city', 'country', 'education', 'occupationCat']
    readonly_fields = ['submitted_at']
    ordering = ['-submitted_at']

    actions = [
        'export_selected_to_excel',
        'export_selected_to_excel_with_images',
        'download_images_zip',
    ]
    @admin.action(description='Download candidate images as ZIP')
    def download_images_zip(self, request, queryset):
        import io, zipfile, os
        from django.http import HttpResponse
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for obj in queryset:
                if hasattr(obj, 'photo') and obj.photo:
                    try:
                        img_path = obj.photo.path
                        if os.path.exists(img_path):
                            sr_number = self.serial_number(obj)
                            name = obj.name.replace(' ', '_') if hasattr(obj, 'name') else ''
                            dob = obj.dob.replace(' ', '_') if hasattr(obj, 'dob') else ''
                            filename = f"{sr_number}_{name}_{dob}{os.path.splitext(img_path)[1]}"
                            zip_file.write(img_path, f"divorce_sammelan_photos/{filename}")
                    except Exception:
                        pass
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=divorce_sammelan_photos.zip'
        return response

    @admin.action(description='Export selected Divorce Sammelan Forms to Excel (with images)')
    def export_selected_to_excel_with_images(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage
        import os

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Divorce Sammelan Forms"

        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Photo', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)

        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]

        row_num = 2
        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            row = [
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, '', obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ]
            ws.append(row)
            # Embed photo if available
            if hasattr(obj, 'photo') and obj.photo:
                try:
                    img_path = obj.photo.path
                    if os.path.exists(img_path):
                        pil_img = PILImage.open(img_path)
                        img_byte_arr = BytesIO()
                        pil_img.thumbnail((100, 100))
                        pil_img.save(img_byte_arr, format='PNG')
                        img_byte_arr.seek(0)
                        img = OpenpyxlImage(img_byte_arr)
                        img.width = 80
                        img.height = 80
                        img_col = headers.index('Photo') + 1
                        img.anchor = f"{get_column_letter(img_col)}{row_num}"
                        ws.add_image(img)
                        ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=divorce_sammelan_forms_with_images.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export selected Divorce Sammelan Forms to Excel (without images)')
    def export_selected_to_excel_without_images(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Divorce Sammelan Forms"

        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)

        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]

        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            ws.append([
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])

        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=divorce_sammelan_forms_without_images.xlsx'
        wb.save(response)
        return response

    @admin.action(description='Export selected Divorce Sammelan Forms to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Divorce Sammelan Forms"

        headers = [
            'Serial No.', 'Name', 'Gender', 'DOB', 'Marital Status', 'Disability', 'Time of Birth', 'Birth Place', 'City', 'Country',
            'Visa', 'Height', 'Weight', 'Education', 'Education Detail', 'Occupation Category', 'Occupation Details',
            'Salary', 'Shani', 'Hobbies', 'Father', 'Mother', 'Father WhatsApp', 'Mother WhatsApp', 'Caste', 'Gotra',
            'Kuldevi', 'Siblings', 'Eating Habits', 'Alcohol', 'Smoke', 'Other Habit', 'Legal Case',
            'Location Choice', 'Age Gap', 'Education Choice', 'Other Choice', 'Who', 'Registered Mobile', 'Residence Category', 'Nadi',
            'Email', 'WhatsApp', 'Declaration', 'Submitted At'
        ]
        ws.append(headers)

        # Get queryset ordered by submitted_at for serial number stability
        export_queryset = self.get_queryset(request)
        pk_list = list(export_queryset.values_list('pk', flat=True))
        selected_ids = set(queryset.values_list('pk', flat=True))
        export_objs = [obj for obj in export_queryset if obj.pk in selected_ids]

        for obj in export_objs:
            try:
                serial_no = pk_list.index(obj.pk) + 1
            except ValueError:
                serial_no = '-'
            ws.append([
                serial_no, obj.name, obj.gender, obj.dob, obj.marital, obj.disability, obj.tob, obj.birthPlace, obj.city, obj.country,
                obj.visa, obj.height, obj.weight, obj.education, obj.educationDetail, obj.occupationCat, obj.occupationDetails,
                obj.salary, obj.shani, obj.hobbies, obj.father, obj.mother, obj.fatherWp, obj.motherWp, obj.caste, obj.gotra,
                obj.kuldevi, obj.siblings, obj.eating_habbits, obj.alcohol, obj.smoke, obj.other_habbit, obj.legal_case,
                obj.locChoice, obj.ageGap, obj.eduChoice, obj.otherChoice, obj.who, obj.regMobile, obj.resCat, obj.nadi,
                obj.email, obj.whatsapp, obj.declaration, obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else ''
            ])

        for i, column in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = 20

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=divorce_sammelan_forms.xlsx'
        wb.save(response)
        return response


from django import forms

@admin.register(BookletCampAdvBooking)
class BookletCampAdvBookingAdmin(admin.ModelAdmin):
    list_display = ('name', 'booking_date', 'phone', 'city', 'book', 'created_at')
    search_fields = ('name', 'phone', 'city', 'book')
    list_filter = ('booking_date', 'created_at', 'city', 'book')
    formfield_overrides = {
        # All CharFields as plain text
        forms.CharField: {'widget': forms.TextInput},
        # DateField as date input
        forms.DateField: {'widget': forms.DateInput(attrs={'type': 'date'})},
    }


# Bhudev Kalakaar 2026 Talent Registration Admin
@admin.register(BhudevKalakaar2026Registration)
class BhudevKalakaar2026RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'fullName',
        'gender',
        'dateOfBirth',
        'ageGroup',
        'talent',
        'city',
        'whatsappNumber',
        'terms',
        'photo_link',
        'submitted_at',
    )
    search_fields = ('fullName', 'city', 'whatsappNumber', 'talent', 'dateOfBirth')
    list_filter = ('gender', 'ageGroup', 'terms', 'submitted_at')
    readonly_fields = ('submitted_at', 'photo_link')
    fieldsets = (
        ('Personal Information', {
            'fields': ('fullName', 'gender', 'dateOfBirth', 'ageGroup')
        }),
        ('Talent Details', {
            'fields': ('talent',)
        }),
        ('Contact Information', {
            'fields': ('city', 'whatsappNumber')
        }),
        ('Submission', {
            'fields': ('photo', 'photo_link', 'terms', 'submitted_at')
        }),
    )
    
    def photo_link(self, obj):
        if obj.photo:
            return format_html('<a href="{}" target="_blank">View Image</a>', obj.photo.url)
        return "No photo uploaded"
    
    photo_link.short_description = "Photo Link"
from .models import StageIntroduction39th, FarsanStallBooking

@admin.register(StageIntroduction39th)
class StageIntroduction39thAdmin(admin.ModelAdmin):
    list_display = ['serial_number', 'candidate_name', 'gender', 'dob', 'current_city', 'education', 'photo_preview', 'event_city', 'created_at']
    search_fields = ['candidate_name', 'current_city', 'event_city']
    list_filter = ['gender', 'event_city', 'created_at']
    readonly_fields = ['photo_preview']
    actions = ['export_selected_to_excel']

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Sr. No.'

    def photo_preview(self, obj):
        if obj.photo:
            from django.utils.html import format_html
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px; border-radius: 6px;" /></a>',
                obj.photo.url, obj.photo.url
            )
        return "No Photo"
    photo_preview.short_description = "Photo"

    @admin.action(description='Export selected stage introductions to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Stage Introductions"

        headers = ['Sr. No.', 'Candidate Name', 'Gender', 'Date of Birth', 'Current City', 'Education', 'Event City', 'Photo', 'Created At']
        ws.append(headers)

        column_widths = [10, 25, 12, 15, 20, 30, 25, 20, 22]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        all_qs = self.get_queryset(request)
        pk_list = list(all_qs.values_list('pk', flat=True))

        row_num = 2
        for obj in queryset:
            try:
                sr_no = pk_list.index(obj.pk) + 1
            except ValueError:
                sr_no = '-'
            
            row = [
                sr_no,
                obj.candidate_name,
                obj.gender,
                obj.dob if obj.dob else '',
                obj.current_city,
                obj.education if obj.education else '',
                obj.event_city,
                '',
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            if obj.photo:
                try:
                    img_path = obj.photo.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(8)}{row_num}"
                    ws.add_image(img)
                except Exception:
                    pass
            
            ws.row_dimensions[row_num].height = 65
            row_num += 1

        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="stage_introductions.xlsx"'
        wb.save(response)
        return response




@admin.register(FarsanStallBooking)
class FarsanStallBookingAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'applicant_name', 'business_name', 'business_type', 'city',
        'whatsapp_number', 'email', 'event_city', 'stall_fee',
        'payment_screenshot_preview', 'created_at'
    ]
    list_filter = ['business_type', 'event_city', 'created_at']
    search_fields = ['applicant_name', 'business_name', 'city', 'whatsapp_number', 'email']
    readonly_fields = ['created_at', 'payment_screenshot_preview']
    actions = ['export_selected_to_excel']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('created_at')

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Serial No.'
    serial_number.admin_order_field = None

    def payment_screenshot_preview(self, obj):
        if obj.payment_screenshot:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px; border-radius: 6px;" /></a>',
                obj.payment_screenshot.url, obj.payment_screenshot.url
            )
        return "No Screenshot"
    payment_screenshot_preview.short_description = "Payment Screenshot"

    @admin.action(description='Export selected farsan stall bookings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Farsan Stall Bookings"

        headers = ['Sr. No.', 'Applicant Name', 'Business Name', 'Business Type', 'City', 'WhatsApp Number', 'Email', 'Event City', 'Stall Fee', 'Payment Screenshot', 'Created At']
        ws.append(headers)

        column_widths = [10, 20, 20, 20, 20, 30, 25, 15, 15, 20, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        all_qs = self.get_queryset(request)
        pk_list = list(all_qs.values_list('pk', flat=True))

        row_num = 2
        for obj in queryset:
            try:
                sr_no = pk_list.index(obj.pk) + 1
            except ValueError:
                sr_no = '-'
            row = [
                sr_no,
                obj.applicant_name,
                obj.business_name,
                obj.get_business_type_display() if hasattr(obj, 'get_business_type_display') else obj.business_type,
                obj.city,
                obj.whatsapp_number,
                obj.email,
                obj.event_city,
                obj.stall_fee,
                '',
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S') if obj.created_at else '',
            ]
            ws.append(row)

            if obj.payment_screenshot:
                try:
                    img_path = obj.payment_screenshot.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(10)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception as e:
                    pass
            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=farsan_stall_bookings.xlsx'
        wb.save(response)
        return response


from .models import CandidateGroupPosting

@admin.register(CandidateGroupPosting)
class CandidateGroupPostingAdmin(admin.ModelAdmin):
    list_display = [
        'serial_number', 'candidate_name', 'dob', 'city', 'education',
        'photo_preview', 'submitted_at',
    ]
    list_filter = ['city', 'submitted_at']
    search_fields = ['candidate_name', 'city', 'education']
    readonly_fields = ['submitted_at', 'photo_preview']
    actions = ['export_selected_to_excel']

    def get_changelist_instance(self, request):
        self.admin_view_request = request
        return super().get_changelist_instance(request)

    def serial_number(self, obj):
        request = getattr(self, 'admin_view_request', None)
        if request is None:
            return '-'
        queryset = self.get_queryset(request)
        pk_list = list(queryset.values_list('pk', flat=True))
        try:
            return pk_list.index(obj.pk) + 1
        except ValueError:
            return '-'
    serial_number.short_description = 'Sr. No.'

    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px; border-radius: 6px;" /></a>',
                obj.photo.url, obj.photo.url
            )
        return "No Photo"
    photo_preview.short_description = "Photo"

    @admin.action(description='Export selected candidate postings to Excel')
    def export_selected_to_excel(self, request, queryset):
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from io import BytesIO
        from django.http import HttpResponse
        from PIL import Image as PILImage

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Candidate Group Postings"

        headers = ['Sr. No.', 'Candidate Name', 'Date of Birth', 'City', 'Education', 'Photo', 'Submitted At']
        ws.append(headers)

        column_widths = [10, 25, 15, 20, 30, 20, 22]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        all_qs = self.get_queryset(request)
        pk_list = list(all_qs.values_list('pk', flat=True))

        row_num = 2
        for obj in queryset:
            try:
                sr_no = pk_list.index(obj.pk) + 1
            except ValueError:
                sr_no = '-'
            row = [
                sr_no,
                obj.candidate_name,
                obj.dob if obj.dob else '',
                obj.city,
                obj.education,
                '',
                obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else '',
            ]
            ws.append(row)

            if obj.photo:
                try:
                    img_path = obj.photo.path
                    pil_img = PILImage.open(img_path)
                    img_byte_arr = BytesIO()
                    pil_img.save(img_byte_arr, format='PNG')
                    img_byte_arr.seek(0)
                    img = OpenpyxlImage(img_byte_arr)
                    img.width = 80
                    img.height = 80
                    img.anchor = f"{get_column_letter(6)}{row_num}"
                    ws.add_image(img)
                    ws.row_dimensions[row_num].height = 60
                except Exception:
                    pass
            row_num += 1

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = 'attachment; filename=candidate_group_postings.xlsx'
        wb.save(response)
        return response
