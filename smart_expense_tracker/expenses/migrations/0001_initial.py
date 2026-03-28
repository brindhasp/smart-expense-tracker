from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='Expense',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('description', models.CharField(max_length=255)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10)),
                ('category', models.CharField(
                    choices=[
                        ('Food', 'Food & Dining'),
                        ('Travel', 'Travel & Transport'),
                        ('Shopping', 'Shopping'),
                        ('Entertainment', 'Entertainment'),
                        ('Health', 'Health & Medical'),
                        ('Utilities', 'Utilities & Bills'),
                        ('Education', 'Education'),
                        ('Housing', 'Housing & Rent'),
                        ('Personal', 'Personal Care'),
                        ('Other', 'Other'),
                    ],
                    default='Other',
                    max_length=50,
                )),
                ('date', models.DateField()),
                ('notes', models.TextField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='expenses',
                    to='auth.user',
                )),
            ],
            options={
                'ordering': ['-date', '-created_at'],
            },
        ),
    ]
