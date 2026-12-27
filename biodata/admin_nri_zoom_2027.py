from django.contrib import admin
from django.http import HttpResponse
from openpyxl import Workbook
from .models_nri_zoom_2027 import NriZoom2027Registration


@admin.register(NriZoom2027Registration)
class NriZoom2027RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'birthdate',
        'whatsapp_number',
        'gender',
        'current_city',
        'is_nri_member',
        'participate_as',
        'submitted_at',
    )
    list_filter = ('gender', 'is_nri_member', 'submitted_at')
    search_fields = ('name', 'whatsapp_number', 'current_city', 'participate_as')
    readonly_fields = ('submitted_at',)
    ordering = ['-submitted_at']
    actions = ['export_to_excel']

    @admin.action(description='Export selected registrations to Excel')
    def export_to_excel(self, request, queryset):
        wb = Workbook()
        ws = wb.active
        ws.title = 'NRI Zoom 2027'

        headers = [
            'Name',
            'Birthdate',
            'WhatsApp Number',
            'Gender',
            'Current City',
            'NRI Member',
            'Participate As',
            'Submitted At',
        ]
        ws.append(headers)

        for obj in queryset:
            ws.append([
                obj.name,
                obj.birthdate.strftime('%Y-%m-%d') if obj.birthdate else '',
                obj.whatsapp_number,
                obj.gender,
                obj.current_city,
                obj.is_nri_member,
                obj.participate_as,
                obj.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if obj.submitted_at else '',
            ])

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="nri_zoom_2027_registrations.xlsx"'
        wb.save(response)
        return response
