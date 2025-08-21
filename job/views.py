from rest_framework.decorators import api_view

from job.models import Job
from jobbyBackend.utils.response import CustomResponse, ErrorResponse
from django.db.models import F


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
            all_jobs = all_jobs.filter(title__icontains=search)



        print("SQL Query:", all_jobs.query)

        all_jobs_values = all_jobs.annotate(company_name=F('company__name'), company_logo_url=F("company__logo_url")).values('id',"title","description","location","package_per_annum","rating","employment_type","company_name",'company_logo_url')

        total_jobs = all_jobs_values.count()

        all_jobs_list = list(all_jobs_values[offset : offset + limit ])
        print("Result:", all_jobs_list)
        

        if len(all_jobs_list) > 0:
            return CustomResponse(data={"jobs" : all_jobs_list, "total":total_jobs})
        
        else:
            return CustomResponse(data={"jobs":[], "total":0}, message="No Result", status_code=200)
        
    except Exception as e: 
        return ErrorResponse(message="Something wrong. While getting jobs", errors=[str(e)], status_code=500 )
