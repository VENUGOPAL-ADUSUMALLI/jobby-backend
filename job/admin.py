from django.contrib import admin
from .models import Job, Skill, Company

# Register your models here.
admin.site.register(Job)
admin.site.register(Skill)
admin.site.register(Company)