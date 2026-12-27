from django.contrib import admin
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
