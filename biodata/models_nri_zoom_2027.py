from django.db import models


class NriZoom2027Registration(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]

    NRI_STATUS_CHOICES = [
        ('Yes', 'Yes, I am an NRI Member'),
        ('No', 'No, I am not an NRI Member'),
    ]

    name = models.CharField(max_length=150, verbose_name="Full Name")
    birthdate = models.DateField(verbose_name="Birthdate", null=True, blank=True)
    whatsapp_number = models.CharField(max_length=20, verbose_name="WhatsApp Number")
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, verbose_name="Gender")
    current_city = models.CharField(max_length=150, verbose_name="Current City")
    is_nri_member = models.CharField(max_length=10, choices=NRI_STATUS_CHOICES, verbose_name="Are you NRI Member or not?")
    participate_as = models.CharField(max_length=255, verbose_name="Participate As")
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="Submitted At")

    class Meta:
        verbose_name = "NRI Zoom 2027 Registration"
        verbose_name_plural = "NRI Zoom 2027 Registrations"
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.name} ({self.whatsapp_number}) - {self.current_city}"
