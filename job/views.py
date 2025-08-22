from rest_framework.decorators import api_view

from job.models import Job
from jobbyBackend.utils.response import CustomResponse, ErrorResponse
from django.db.models import F, Q


# Create your views here.

@api_view(['GET'])
def api_get_all_jobs(request):
    emp_type : str = request.GET.get('employment_type', '')
    minimum_package : str = request.GET.get('minimum_package', '0')
    search : str = request.GET.get('search', '')

    employment_list : list = emp_type.split(',') if emp_type.strip() != "" else []

    try:
        limit = int(request.GET.get('limit', 10))  # default 10
    except Exception as e:
        limit = 10

    try:
        offset = int(request.GET.get('offset', 0))  # default 0
    except Exception as e:
        offset = 0

    try:
        minimum_package = int(minimum_package.strip())
    except:
        minimum_package = 0


    try:
        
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
        
        for job in all_jobs_list:
            desc = job.get('description', '')
            if len(desc) > 400:
                job['description'] = desc[:400] + "..."
            else:
                job['description'] = desc

        if len(all_jobs_list) > 0:
            return CustomResponse(data={"jobs" : all_jobs_list, "total":total_jobs})
        
        else:
            return CustomResponse(data={"jobs":[], "total":0}, message="No Result", status_code=200)
        
    except Exception as e: 
        return ErrorResponse(message="Something wrong. While getting jobs", errors=[str(e)], status_code=500 )


@api_view(['GET'])
def api_get_job_detail(request, job_id):
    try:
        job_id: int = int(job_id)
    except Exception as e:
        print(e)
        return ErrorResponse("Invalid job id", 400)

    try: 
        job_detail = Job.objects.annotate(
            company_name=F('company__name'), 
            company_logo_url=F("company__logo_url"),
            company_website_url=F("company__website_url")
        ).filter(id=job_id).select_related('company').prefetch_related('skills','similar_jobs')

        print("job_detail", job_detail)
        
        skills = job_detail[0].skills.all().values('name', 'image_url')

        similar_jobs = job_detail[0].similar_jobs.annotate(
            company_name=F('company__name'), 
            company_logo_url=F("company__logo_url")
        ).all().values(
            'id',"title","description","location","package_per_annum","rating","employment_type","company_name",'company_logo_url'
        )

        life_at_company = {
            "description":job_detail[0].company.life_at_description,
            "image_url":job_detail[0].company.life_at_image_url
        }
       
        print(life_at_company)

        job_detail_dict = job_detail.values()[0]
        
        return CustomResponse({"job_details":{**job_detail_dict, "skills":skills, "life_at_company":life_at_company}, "similar_jobs":similar_jobs})

    except Exception as e: 
        print(e)
        return ErrorResponse("Oops")
    
