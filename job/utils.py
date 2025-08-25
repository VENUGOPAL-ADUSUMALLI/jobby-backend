from django.db.models import Q, F

from .exceptions import JobNotFoundException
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
        

def get_job_details_with_related_by_id(job_id: int):
    job_detail = Job.objects.annotate(
            company_name=F('company__name'), 
            company_logo_url=F("company__logo_url"),
            company_website_url=F("company__website_url")
        ).filter(id=job_id).select_related('company').prefetch_related('skills','similar_jobs')

    print("job_detail", job_detail)

    job_details_db_obj = job_detail.first()

    if not job_details_db_obj:
        raise JobNotFoundException("Job not found")

    skills = job_details_db_obj.skills.all().values('name', 'image_url')

    similar_jobs = job_details_db_obj.similar_jobs.annotate(
        company_name=F('company__name'), 
        company_logo_url=F("company__logo_url")
    ).all().values(
        'id',"title","description","location","package_per_annum","rating","employment_type","company_name",'company_logo_url'
    )

    life_at_company = {
        "description":job_details_db_obj.company.life_at_description,
        "image_url":job_details_db_obj.company.life_at_image_url
    }
    
    print(life_at_company)

    job_detail_dict = job_detail.values().first()
        
    return {
        "job_details": {
            **job_detail_dict,
            "skills": list(skills),
            "life_at_company": life_at_company
        },
        "similar_jobs": list(similar_jobs)
    }