
from django import forms

from .models import FlipBookAccessRegistration, StudentBookResaleRegistration

# Form for Flip-Book Access Registration
class FlipBookAccessRegistrationForm(forms.ModelForm):
    class Meta:
        model = FlipBookAccessRegistration
        fields = ['candidate_name', 'dob', 'gender', 'city', 'whatsapp', 'email']
        labels = {
            'candidate_name': 'Name of Candidate',
            'dob': 'Candidate Date of Birth',
            'gender': 'Candidate Gender',
            'city': 'Current City',
            'whatsapp': 'WhatsApp Number',
            'email': 'Email ID',
        }

# Form for 39th Sammelan Biodata
from .models import Sammelan39Biodata
class StudentBookResaleRegistrationForm(forms.ModelForm):
    class Meta:
        model = StudentBookResaleRegistration
        fields = [
            'student_name', 'father_name', 'mother_name', 'dob', 'gender', 'standard', 'school', 'board',
            'mother_whatsapp', 'father_whatsapp', 'area', 'contact_details', 'participate'
        ]
        labels = {
            'student_name': 'Student Name',
            'father_name': 'Father Name',
            'mother_name': 'Mother Name',
            'dob': 'Date of Birth',
            'gender': 'Gender',
            'standard': 'Std (Class)',
            'school': 'School',
            'board': 'Board',
            'mother_whatsapp': 'Mother WhatsApp Number',
            'father_whatsapp': 'Father WhatsApp Number',
            'area': 'Area / Locality',
            'contact_details': 'Contact Details (Address / Landmark / Email)',
            'participate': 'I want to participate',
        }

class Sammelan39BiodataForm(forms.ModelForm):
    class Meta:
        model = Sammelan39Biodata
        fields = '__all__'
        labels = {
            'name': 'Candidate Full Name',
            'gender': 'Gender',
            'dob': 'Date of Birth',
            'marital': 'Marital Status',
            'disability': 'Any Disability or Minor Problem?',
            'tob': 'Birth Time',
            'birthPlace': 'Birth Place',
            'city': 'Current City',
            'country': 'Current Country',
            'visa': 'Visa Status',
            'height': 'Height',
            'weight': 'Weight (kg)',
            'education': 'Education',
            'educationDetail': 'Education Detail',
            'occupationCat': 'Occupation Type',
            'occupationDetails': 'Company / Business Name',
            'salary': 'Monthly Income (Rs.)',
            'shani': 'Shani / Mangal',
            'hobbies': 'Hobbies',
            'father': "Father's Name",
            'mother': "Mother's Name",
            'fatherWp': "Father's Mobile No.",
            'motherWp': "Mother's Mobile No.",
            'caste': 'Type of Brahmin',
            'gotra': 'Gotra',
            'kuldevi': 'Kuldevi',
            'siblings': 'Siblings (Brother / Sister)',
            'eating_habbits': 'Eating Habits',
            'alcohol': 'Alcoholic Drinks?',
            'smoke': 'Smoke?',
            'other_habbit': 'Any Other Habit?',
            'legal_case': 'Any Legal or Police Case?',
            'locChoice': "Partner's Location",
            'ageGap': "Partner's Age Bracket",
            'eduChoice': "Partner's Education",
            'otherChoice': 'Any Other Specific Choice',
            'who': 'Who is doing this Registration?',
            'regMobile': 'Mobile No. (person registering)',
            'resCat': 'Current Residence Area',
            'nadi': 'Nadi',
            'email': 'Email Address',
            'whatsapp': 'WhatsApp Number',
            'photo': 'Upload Candidate Photo',
            'declaration': 'Declaration',
        }
# Ensure forms is imported for new form

# 40 Plus Sammelan Form
from .models import FortyPlusSammelan, SaurasthraKutchSammelan, SamstaGujaratRegistration
from .models_37th_sammelan import Sammelan37MumbaiMaharashtra

class FortyPlusSammelanForm(forms.ModelForm):
    class Meta:
        model = FortyPlusSammelan
        fields = '__all__'


class Sammelan37MumbaiMaharashtraForm(forms.ModelForm):
    RESCAT_CHOICES = [
        ('gujarat_region', 'Gujarat Region (North or Central or South)'),
        ('saurashtra_region', 'Saurashtra Region'),
        ('kachchh_region', 'Kachchh Region'),
        ('mumbai_maharashtra', 'Mumbai & Maharashtra Region'),
        ('rest_of_india', 'Rest of Indian Region (except Gujarat & Maharashtra)'),
        ('nri', 'NRI (Any Visa)'),
    ]
    resCat = forms.ChoiceField(choices=RESCAT_CHOICES, required=True, label='Current Residence Area')
    class Meta:
        model = Sammelan37MumbaiMaharashtra
        fields = '__all__'


class SaurasthraKutchSammelanForm(forms.ModelForm):
    RESCAT_CHOICES = [
        ('gujarat_region', 'Gujarat Region (North or Central or South)'),
        ('saurashtra_region', 'Saurashtra Region'),
        ('kachchh_region', 'Kachchh Region'),
        ('mumbai_maharashtra', 'Mumbai & Maharashtra Region'),
        ('rest_of_india', 'Rest of Indian Region (except Gujarat & Maharashtra)'),
        ('nri', 'NRI (Any Visa)'),
    ]
    resCat = forms.ChoiceField(choices=RESCAT_CHOICES, required=True, label='Current Residence Area')
    class Meta:
        model = SaurasthraKutchSammelan
        fields = '__all__'


class SamstaGujaratRegistrationForm(forms.ModelForm):
    """Dedicated backend form for the Samsta Gujarat registration."""
    class Meta:
        model = SamstaGujaratRegistration
        exclude = ['payment_status', 'submitted_at']
# Form for Booklet Library submissions
from .models import BookletLibrarySubmission

class BookletLibraryForm(forms.ModelForm):
    class Meta:
        model = BookletLibrarySubmission
        fields = ['name', 'dob', 'gender', 'city', 'whatsapp', 'email']
        labels = {
            'name': 'Candidate Name',
            'dob': 'Date of Birth',
            'gender': 'Gender',
            'city': 'Current City',
            'whatsapp': 'WhatsApp Number',
            'email': 'Email Address',
        }
        widgets = {
            'dob': forms.TextInput(attrs={'placeholder': 'DD-MM-YYYY'}),
            'gender': forms.RadioSelect(choices=[('male', 'Male'), ('female', 'Female')]),
        }
from django import forms
from .models import CandidateBiodata, MegaBookletCorrectionRequest, SammelanPaymentForm, AdvanceBookletBooking, CourierBooklet35thBooking, BookletEbooklet40thBooking
from .models import DivorceSammelanForm, PhysicalForm

class CandidateBiodataForm(forms.ModelForm):
    class Meta:
        model = CandidateBiodata
        fields = '__all__'
        labels = {
            'candidate_name': 'Name Of Candidate / ઉમેદવાર નું નામ',
            'dob': 'Date Of Birth',
            'birth_time': 'Time Of Birth',
            'birth_place': 'Birth Place',
            'height': 'Height (In Feet)',
            'weight': 'Weight (In KG)',
            'education': 'Highest Education Category',
            'education_details': 'Education',
            'occupation': 'Job/Business/Occupation Category',
            'occupation_details': 'Details on Job / Business / Occupation',
            'monthly_income': 'Salary (optional) Per Month Salary)',
            'partner_education': 'Choice Of Education (Partner Preference)',
            'partner_location': 'Choice Of Location (Partner Preference)',
            'partner_age_bracket': 'Choice Of Age Gap/ Difference in Year (Partner Preference)',
            'declaration': 'Declaration : હું અહીં ખાત્રી આપુ છું કે, મે ભરેલી, ઉપરોક્ત બધી માહિતી ખરી છે. સાચી છે, અને મે બધી માહિતી ચેક કરી લીધી છે. મારો બાયોડેટા લેટેસ્ટ બુકલેટ મા સમાવેશ કરશો. (I hereby declare that all above info filled by myself is correct & all right and i have checked all info before submission of this Form. Please include my Biodata in latest Biodata Booklet)',
            'declaration_agree': 'Agree (ઉપર મુજબ હું માનું છું અને તેમ કરીશ) - મારો બાયોડેટા બુકલેટ માં ચોક્કસ સમાવેશ કરશોજી',
            'declaration_disagree': 'Disagree (ઉપર મુજબ હું નહિ માનું)  - મારો બાયોડેટા કેન્સલ કરી દેજો',
            'gender': 'Candidate Gender',
            'registration_by': 'Who is doing this Registration ? (કોણ રેજીસ્ટ્રેશન કરી રહ્યું છે ? એ વિગત અહીં લખશો)   Example : SELF / Candidate\'s Father (Name) / Candidate\'s Mother (Name) /  Candidate\'s Brother (Name)  , etc',
            'registrant_mobile': 'જે આ રેજીસ્ટ્રેશન કરી રહ્યું છે , તે અહીં પોતાનો MOBILE નંબર લખશો // Mention here your own Mobile Number (for Reference & Verification Purpose)',
            'residence_area_category': 'Candidate Current Residence Area Category',
            'current_country': 'Candidate Current Country',
            'visa_status': 'Visa or Residence Status Of Candidate',
            'photograph': 'Upload 1 Candidate Photo (Photo Should be Clear visible front-face, Bright light on Face, No Goggles or Cap , Close-up photo or Passport Size Photo is required)',
            'mother_mobile': "Mother's Whatsapp Number",
            'father_mobile': "Father's Whatsapp Number",
            'whatsapp_number': "Whatsapp Number (For verification)",
            'kuldevi': 'Any Disability/ Details',
        }

class MegaBookletCorrectionForm(forms.ModelForm):
    class Meta:
        model = MegaBookletCorrectionRequest
        fields = [
            'candidate_name',
            'city',
            'whatsapp_number',
            'booklet_serial',
            'booklet_name',
            'correction_description',
        ]
        labels = {
            'candidate_name': 'Candidate Name',
            'city': 'City',
            'whatsapp_number': 'WhatsApp Number',
            'booklet_serial': 'Booklet Serial Number',
            'booklet_name': 'Booklet Name',
            'correction_description': 'Correction Request Description',
        }
        widgets = {
            'correction_description': forms.Textarea(attrs={'rows': 4}),
        }


class SammelanPaymentFormForm(forms.ModelForm):
    class Meta:
        model = SammelanPaymentForm
        fields = ['name', 'date_of_birth', 'mobile_number', 'marital_status', 'booklet_delivery_option', 'delivery_address', 'area_pincode', 'payment_screenshot']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name',
                'required': True
            }),
            'date_of_birth': forms.TextInput(attrs={
                'class': 'form-control dob-input',
                'placeholder': 'DD-MM-YYYY',
                'maxlength': '10',
                'required': True
            }),
            'mobile_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your mobile number',
                'required': True
            }),
            'marital_status': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your marital status',
                'required': True
            }),
            'booklet_delivery_option': forms.RadioSelect(attrs={
                'class': 'form-check-input',
                'required': True
            }),
            'delivery_address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter complete delivery address',
                'rows': 3
            }),
            'area_pincode': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter area pincode'
            }),
            'payment_screenshot': forms.FileInput(attrs={
                'class': 'form-control',
                'required': True
            })
        }


# Divorce Sammelan Form
class DivorceSammelanFormForm(forms.ModelForm):
    class Meta:
        model = DivorceSammelanForm
        fields = '__all__'


# Courier Booklet Form (35th Event)
class CourierBooklet35thForm(forms.ModelForm):
    class Meta:
        model = CourierBooklet35thBooking
        fields = [
            'name',
            'city',
            'whatsapp_number',
            'email',
            'girls_booklet_with',
            'boys_booklet_with',
            'courier_address',
            'payment_screenshot',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your city'
            }),
            'whatsapp_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter WhatsApp number'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email'
            }),
            'courier_address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter delivery address (Phone number, area pincode)',
                'rows': 3
            }),
        }
        labels = {
            'courier_address': 'Delivery Address (Phone number, area pincode)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'courier_address' in self.fields:
            self.fields['courier_address'].label = 'Delivery Address (Phone number, area pincode)'
        required_fields = ['name', 'city', 'whatsapp_number', 'email', 'payment_screenshot', 'courier_address']
        for field_name in self.fields:
            self.fields[field_name].required = field_name in required_fields

    def clean(self):
        cleaned_data = super().clean()
        girls_booklet_with = cleaned_data.get('girls_booklet_with')
        boys_booklet_with = cleaned_data.get('boys_booklet_with')
        courier_address = cleaned_data.get('courier_address')

        # At least one booklet type must be chosen
        if not (girls_booklet_with or boys_booklet_with):
            raise forms.ValidationError("Please select at least one booklet type (Girls/Boys).")

        # Courier address required
        if not courier_address:
            self.add_error('courier_address', 'Delivery address is required for courier service.')

        # Calculate total: ₹700 per booklet + ₹100 courier charge (if at least one selected)
        total = 0
        price_per_booklet = 700
        courier_charge = 100
        selected = 0
        if girls_booklet_with:
            total += price_per_booklet
            selected += 1
        if boys_booklet_with:
            total += price_per_booklet
            selected += 1
        if selected > 0:
            total += courier_charge
        cleaned_data['total_amount'] = total

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if 'total_amount' in self.cleaned_data:
            instance.total_amount = self.cleaned_data['total_amount']
        if commit:
            instance.save()
        return instance


# Booklet & E-Booklet Form (39th Event - Dedicated Backend Form)
class BookletEbooklet39thForm(forms.ModelForm):
    BOOKLET_700_FIELDS = ['booklet_40_girls', 'booklet_40_boys', 'girls_booklet_with', 'boys_booklet_with']
    BOOKLET_500_FIELDS = [
        'booklet_38_girls', 'booklet_38_boys',
        'booklet_37_girls', 'booklet_37_boys',
        'booklet_36_girls', 'booklet_36_boys',
        'booklet_35_girls', 'booklet_35_boys',
    ]
    EBOOKLET_300_FIELDS = [
        'ebooklet_40_girls', 'ebooklet_40_boys',
        'girls_ebooklet', 'boys_ebooklet',
        'ebooklet_38_girls', 'ebooklet_38_boys',
        'ebooklet_37_girls', 'ebooklet_37_boys',
        'ebooklet_36_girls', 'ebooklet_36_boys',
        'ebooklet_35_girls', 'ebooklet_35_boys',
    ]

    class Meta:
        model = BookletEbooklet40thBooking
        fields = [
            'name',
            'city',
            'whatsapp_number',
            'email',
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
            'courier_address',
            'payment_screenshot',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your city'
            }),
            'whatsapp_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter WhatsApp number'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email'
            }),
            'courier_address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter delivery address (Phone number, area pincode)',
                'rows': 3
            }),
        }
        labels = {
            'courier_address': 'Delivery Address (Phone number, area pincode)',
            'ebooklet_40_girls': 'Girls E-Booklet = ₹300',
            'ebooklet_40_boys': 'Boys E-Booklet = ₹300',
            'girls_booklet_with': 'Girls Booklet (456 Biodata) = ₹700',
            'boys_booklet_with': 'Boys Booklet (950 Biodata) = ₹700',
            'booklet_38_girls': 'Girls Booklet (130 Biodata) = ₹500',
            'booklet_38_boys': 'Boys Booklet (118 Biodata) = ₹500',
            'booklet_37_girls': 'Girls Booklet (108 Biodata) = ₹500',
            'booklet_37_boys': 'Boys Booklet (255 Biodata) = ₹500',
            'booklet_36_girls': 'Girls Booklet (143 Biodata) = ₹500',
            'booklet_36_boys': 'Boys Booklet (348 Biodata) = ₹500',
            'booklet_35_girls': 'Girls Booklet (170 Biodata) = ₹500',
            'booklet_35_boys': 'Boys Booklet (212 Biodata) = ₹500',
            'girls_ebooklet': 'Girls E-Booklet (456 Biodata) = ₹300',
            'boys_ebooklet': 'Boys E-Booklet (950 Biodata) = ₹300',
            'ebooklet_38_girls': 'Girls E-Booklet (130 Biodata) = ₹300',
            'ebooklet_38_boys': 'Boys E-Booklet (118 Biodata) = ₹300',
            'ebooklet_37_girls': 'Girls E-Booklet (108 Biodata) = ₹300',
            'ebooklet_37_boys': 'Boys E-Booklet (255 Biodata) = ₹300',
            'ebooklet_36_girls': 'Girls E-Booklet (143 Biodata) = ₹300',
            'ebooklet_36_boys': 'Boys E-Booklet (348 Biodata) = ₹300',
            'ebooklet_35_girls': 'Girls E-Booklet (170 Biodata) = ₹300',
            'ebooklet_35_boys': 'Boys E-Booklet (212 Biodata) = ₹300',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'courier_address' in self.fields:
            self.fields['courier_address'].label = 'Delivery Address (Phone number, area pincode)'
            self.fields['courier_address'].required = False
        required_fields = ['name', 'city', 'whatsapp_number', 'email', 'payment_screenshot']
        for field_name in self.fields:
            if field_name in required_fields:
                self.fields[field_name].required = True

    def clean(self):
        cleaned_data = super().clean()
        courier_address = cleaned_data.get('courier_address')

        all_booklet_fields = self.BOOKLET_700_FIELDS + self.BOOKLET_500_FIELDS
        all_ebooklet_fields = self.EBOOKLET_300_FIELDS

        has_physical_booklet = any(bool(cleaned_data.get(f)) for f in all_booklet_fields)
        has_ebooklet = any(bool(cleaned_data.get(f)) for f in all_ebooklet_fields)

        # At least one booklet or ebooklet type must be chosen
        if not (has_physical_booklet or has_ebooklet):
            raise forms.ValidationError("Please select at least one Booklet or E-Booklet option.")

        # Courier address required if physical booklet selected
        if has_physical_booklet and not courier_address:
            self.add_error('courier_address', 'Delivery address is required for physical booklet courier service.')

        # Calculate total:
        # 39th Booklet: ₹700 per booklet
        # 38th-35th Booklet: ₹500 per booklet
        # Courier charge: ₹100 if at least one physical booklet is selected
        # E-Booklet: ₹300 per ebooklet
        total = 0
        courier_charge = 100
        booklet_count = 0

        for f in self.BOOKLET_700_FIELDS:
            if cleaned_data.get(f):
                total += 700
                booklet_count += 1

        for f in self.BOOKLET_500_FIELDS:
            if cleaned_data.get(f):
                total += 500
                booklet_count += 1

        if booklet_count > 0:
            total += courier_charge

        for f in self.EBOOKLET_300_FIELDS:
            if cleaned_data.get(f):
                total += 300

        cleaned_data['total_amount'] = total
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if 'total_amount' in self.cleaned_data:
            instance.total_amount = self.cleaned_data['total_amount']
        if commit:
            instance.save()
        return instance


# Physical Form for Backend Implementation
class PhysicalFormForm(forms.ModelForm):
    class Meta:
        model = PhysicalForm
        fields = '__all__'
        labels = {
            'name': 'Candidate Name',
            'gender': 'Gender',
            'dob': 'Date of Birth',
            'marital': 'Marital Status',
            'disability': 'Any Disability or Minor Problem?',
            'tob': 'Birth Time',
            'birthPlace': 'Birth Place',
            'city': 'Current City',
            'country': 'Current Country',
            'visa': 'Visa Status',
            'height': 'Height',
            'weight': 'Weight (kg)',
            'education': 'Education',
            'educationDetail': 'Education Detail',
            'occupationCat': 'Occupation Type',
            'occupationDetails': 'Company / Business Name',
            'salary': 'Monthly Income (₹)',
            'shani': 'Shani / Mangal',
            'hobbies': 'Hobbies',
            'father': "Father's Name",
            'mother': "Mother's Name",
            'fatherWp': "Father's Mobile No.",
            'motherWp': "Mother's Mobile No.",
            'caste': 'Type of Brahmin',
            'gotra': 'Gotra',
            'kuldevi': 'Kuldevi',
            'siblings': 'Siblings (Brother/Sister)',
            'eating_habbits': 'Eating Habits',
            'alcohol': 'Alcoholic Drinks?',
            'smoke': 'Smoke?',
            'other_habbit': 'Any Other Habit?',
            'legal_case': 'Any Legal or Police Case?',
            'locChoice': "Partner's Location",
            'ageGap': "Partner's Age Bracket",
            'eduChoice': "Partner's Education",
            'otherChoice': 'Any Other Specific Choice',
            'who': 'Who is doing this Registration?',
            'regMobile': 'Mobile Number (of person registering)',
            'resCat': 'Current Residence Area',
            'nadi': 'Nadi',
            'email': 'Email Address',
            'whatsapp': 'WhatsApp Number',
            'photo': 'Upload Candidate Photo',
            'declaration': 'Declaration',
        }


# Bhudev Kalakaar 2026 Talent Registration Form
from .models import BhudevKalakaar2026Registration

class BhudevKalakaar2026Form(forms.ModelForm):
    class Meta:
        model = BhudevKalakaar2026Registration
        fields = ['fullName', 'gender', 'dateOfBirth', 'ageGroup', 'talent', 'city', 'whatsappNumber', 'photo', 'terms']
        labels = {
            'fullName': 'Full Name of the Participant',
            'gender': 'Gender (Male / Female)',
            'dateOfBirth': 'Date of Birth (DD-MM-YYYY)',
            'ageGroup': 'Age Group',
            'talent': 'Talent Details',
            'city': 'Current Residence City',
            'whatsappNumber': 'WhatsApp Number',
            'photo': 'Participant Photo',
            'terms': 'Terms & Conditions Agreement',
        }
        widgets = {
            'fullName': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter full name',
                'required': True
            }),
            'gender': forms.RadioSelect(choices=[('male', 'Male'), ('female', 'Female')]),
            'dateOfBirth': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'DD-MM-YYYY',
                'maxlength': '10',
                'required': True
            }),
            'ageGroup': forms.RadioSelect(),
            'talent': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter talent details',
                'required': True
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter city name',
                'required': True
            }),
            'whatsappNumber': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter WhatsApp number',
                'type': 'tel',
                'required': True
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'required': True
            }),
            'terms': forms.RadioSelect(choices=[('yes', 'Yes, I Agree'), ('no', "No, I Don't Agree")]),
        }


# Get-Together Registration Form
from .models import GetTogetherRegistration

class GetTogetherRegistrationForm(forms.ModelForm):
    dob = forms.DateField(
        input_formats=['%d-%m-%Y'],
        error_messages={'invalid': 'Please enter date in DD-MM-YYYY format.'}
    )

    class Meta:
        model = GetTogetherRegistration
        fields = ['candidate_name', 'gender', 'dob', 'city', 'whatsapp', 'members']
        labels = {
            'candidate_name': 'Candidate Name',
            'gender': 'Gender',
            'dob': 'Date of Birth',
            'city': 'Current City',
            'whatsapp': 'WhatsApp No.',
            'members': 'How many Members can attend this Program',
        }

from .models import StageIntroduction39th, FarsanStallBooking

class StageIntroduction39thForm(forms.ModelForm):
    class Meta:
        model = StageIntroduction39th
        fields = ['candidate_name', 'gender', 'dob', 'current_city', 'education', 'photo', 'event_city', 'confirmation']


class FarsanStallBookingForm(forms.ModelForm):
    class Meta:
        model = FarsanStallBooking
        fields = [
            'applicant_name',
            'business_name',
            'business_type',
            'city',
            'whatsapp_number',
            'email',
            'event_city',
            'payment_screenshot',
        ]
        widgets = {
            'applicant_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'બહેનનું પૂરું નામ લખો'}),
            'business_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'બિઝનેસ અથવા સ્ટોલનું નામ લખો'}),
            'business_type': forms.Select(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'હાલનું શહેર લખો'}),
            'whatsapp_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'વોટ્સએપ નંબર લખો'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ઈમેલ એડ્રેસ લખો'}),
            'event_city': forms.RadioSelect(attrs={'class': 'form-check-input'}),
        }


# Form for Candidate Group Posting (39th Bhudev Sammelan - WhatsApp Group Post)
from .models import CandidateGroupPosting

class CandidateGroupPostingForm(forms.ModelForm):
    class Meta:
        model = CandidateGroupPosting
        fields = ['candidate_name', 'dob', 'city', 'education', 'photo']
        widgets = {
            'candidate_name': forms.TextInput(attrs={
                'placeholder': 'Enter candidate name',
                'required': True,
            }),
            'dob': forms.TextInput(attrs={
                'placeholder': 'Enter Date of Birth or Age',
                'required': True,
            }),
            'city': forms.TextInput(attrs={
                'placeholder': 'Enter current city',
                'required': True,
            }),
            'education': forms.TextInput(attrs={
                'placeholder': 'Enter education qualification',
                'required': True,
            }),
        }
