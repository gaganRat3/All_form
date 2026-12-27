from django.shortcuts import render, redirect
from .models_nri_zoom_2027 import NriZoom2027Registration


PARTICIPATE_CHOICES = [
    (
        'As a Candidate (To Search Vivah Profile)',
        'As a Candidate (To Search Vivah Profile)',
    ),
    (
        'As a Host & Anchor (To organize Online Meetings in Association with Bhudev Network Org.)',
        'As a Host & Anchor (To organize Online Meetings in Association with Bhudev Network Org.)',
    ),
]


def nri_zoom_2027_form_view(request):
    if request.method == 'POST':
        data = request.POST
        name = data.get('name', '').strip()
        birthdate = data.get('birthdate', '').strip()
        whatsapp_number = data.get('whatsapp_number', '').strip()
        gender = data.get('gender', '').strip()
        current_city = data.get('current_city', '').strip()
        is_nri_member = data.get('is_nri_member', '').strip()
        participate_as_list = data.getlist('participate_as')

        errors = {}
        if not name:
            errors['name'] = 'Name is required.'
        if not birthdate:
            errors['birthdate'] = 'Birthdate is required.'
        if not whatsapp_number or len(whatsapp_number) < 10 or not whatsapp_number.lstrip('+').isdigit():
            errors['whatsapp_number'] = 'Please enter a valid WhatsApp number (at least 10 digits).'
        if gender not in ('Male', 'Female'):
            errors['gender'] = 'Please select your gender.'
        if not current_city:
            errors['current_city'] = 'Current city is required.'
        if is_nri_member not in ('Yes', 'No'):
            errors['is_nri_member'] = 'Please select whether you are an NRI member or not.'
        if not participate_as_list:
            errors['participate_as'] = 'Please select at least one participation option.'

        if errors:
            return render(request, 'biodata/nri_zoom_2027_form.html', {
                'errors': errors,
                'form_data': data,
                'selected_participate_as': participate_as_list,
                'participate_choices': PARTICIPATE_CHOICES,
            })

        registration = NriZoom2027Registration.objects.create(
            name=name,
            birthdate=birthdate,
            whatsapp_number=whatsapp_number,
            gender=gender,
            current_city=current_city,
            is_nri_member=is_nri_member,
            participate_as=', '.join(participate_as_list),
        )
        request.session['nri_zoom_2027_name'] = registration.name
        request.session['nri_zoom_2027_city'] = registration.current_city
        request.session['nri_zoom_2027_role'] = registration.participate_as
        return redirect('nri_zoom_2027_success')

    return render(request, 'biodata/nri_zoom_2027_form.html', {
        'participate_choices': PARTICIPATE_CHOICES,
        'selected_participate_as': [],
    })


def nri_zoom_2027_success_view(request):
    name = request.session.get('nri_zoom_2027_name', '')
    city = request.session.get('nri_zoom_2027_city', '')
    role = request.session.get('nri_zoom_2027_role', '')
    return render(request, 'biodata/nri_zoom_2027_success.html', {
        'name': name,
        'city': city,
        'role': role,
    })
