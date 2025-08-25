from django.db.models import Q, F
from .models import Job 

def get_paginated_filter_jobs(employment_list=[], minimum_package=0, search='', offset=0, limit=10):

    # Start with all jobs
    all_jobs = Job.objects.all()

    print('Employment List Length',len(employment_list))

    # Apply filters conditionally
    if len(employment_list) > 0:
        all_jobs = all_jobs.filter(employment_type__in=employment_list)

    if minimum_package > 0:
        all_jobs = all_jobs.filter(package_per_annum__gte=minimum_package)

    if search:
        all_jobs = all_jobs.filter( 
            Q(title__icontains=search) | 
            Q(description__icontains=search) | 
            Q(company__name__icontains=search) 
        )

    print("SQL Query:", all_jobs.query)

    all_jobs_values = all_jobs.annotate(company_name=F('company__name'), company_logo_url=F("company__logo_url")).values('id',"title","description","location","package_per_annum","rating","employment_type","company_name",'company_logo_url')

    total_jobs = all_jobs_values.count()

    all_jobs_list = list(all_jobs_values[offset : offset + limit ])
    print("Result:", all_jobs_list)

    return all_jobs_list, total_jobs
        