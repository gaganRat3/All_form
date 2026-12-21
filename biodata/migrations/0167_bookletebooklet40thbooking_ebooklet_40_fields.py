from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('biodata', '0166_bookletebooklet40thbooking_booklet_40_boys_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='bookletebooklet40thbooking',
            name='ebooklet_40_boys',
            field=models.BooleanField(default=False, verbose_name='40th Boys E-Booklet (₹300)'),
        ),
        migrations.AddField(
            model_name='bookletebooklet40thbooking',
            name='ebooklet_40_girls',
            field=models.BooleanField(default=False, verbose_name='40th Girls E-Booklet (₹300)'),
        ),
    ]
