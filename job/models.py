from django.db import models

# Create your models here.
class Company(models.Model):
    name = models.CharField(max_length=100)
    logo_url = models.CharField(max_length=100)
    website_url = models.CharField(max_length=100)
    life_at_description = models.TextField()
    life_at_image_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)  # Set once when object is created
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Skill(models.Model):
    name = models.CharField(max_length=50)
    image_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)  # Set once when object is created
    updated_at = models.DateTimeField(auto_now=True)


class Job(models.Model):
    EMPLOYMENT_TYPES = [
        ("FULLTIME", "Full Time"),
        ("PARTTIME", "Part Time"),
        ("CONTRACT", "Contract"),
        ("INTERNSHIP", "Internship"),
    ]

    title = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=50)
    package_per_annum = models.IntegerField()
    rating = models.IntegerField()
    employment_type = models.CharField(max_length=30, choices=EMPLOYMENT_TYPES)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    similar_jobs = models.ManyToManyField("self", blank=True)
    skills = models.ManyToManyField(Skill)
    created_at = models.DateTimeField(auto_now_add=True)  # Set once when object is created
    updated_at = models.DateTimeField(auto_now=True)
