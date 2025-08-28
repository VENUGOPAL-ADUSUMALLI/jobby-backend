from rest_framework.decorators import api_view

from job.models import Job
from .exceptions import JobNotFoundException
from .utils import get_job_details_with_related_by_id, get_paginated_filter_jobs
from jobbyBackend.utils.response import CustomResponse, ErrorResponse
from django.db.models import F, Q


# Create your views here.

@api_view(['GET'])
def api_get_all_jobs(request):
    emp_type: str = request.GET.get('employment_type', '')
    minimum_package: str = request.GET.get('minimum_package', '0')
    search: str = request.GET.get('search', '')

    employment_list: list = emp_type.split(',') if emp_type.strip() != "" else []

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
        all_jobs_list, total_jobs = get_paginated_filter_jobs(employment_list=employment_list,
                                                              minimum_package=minimum_package, search=search,
                                                              limit=limit, offset=offset)

        for job in all_jobs_list:
            desc = job.get('description', '')
            if len(desc) > 400:
                job['description'] = desc[:400] + "..."
            else:
                job['description'] = desc

        if len(all_jobs_list) > 0:
            return CustomResponse(data={"jobs": all_jobs_list, "total": total_jobs})

        else:
            return CustomResponse(data={"jobs": [], "total": 0}, message="No Result", status_code=200)

    except Exception as e:
        return ErrorResponse(message="Something wrong. While getting jobs", errors=[str(e)], status_code=500)


@api_view(['GET'])
def api_get_job_detail(request, job_id):
    try:
        job_id: int = int(job_id)

    except ValueError:
        return ErrorResponse("Invalid job id", 400)

    try:
        # GET job details from db with with skills and life_at_company along with similar jobs
        details = get_job_details_with_related_by_id(job_id)
        return CustomResponse(details)

    except JobNotFoundException:
        return ErrorResponse("Job not found", 400)

    except Exception as e:
        print(e)
        return ErrorResponse("Oops! Error while getting job details", 500)
