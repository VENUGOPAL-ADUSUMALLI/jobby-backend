from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from job.models import Job


# Create your views here.

@api_view(['GET'])
def api_get_all_jobs(request):
    employment_type = request.GET.get('employment_type', '')
    minimum_package = request.GET.get('minimum_package', '0')
    search = request.GET.get('search', '')

    employment_list = employment_type.split(',') if employment_type.strip() != "" else []
    minimum_package = int(minimum_package) if minimum_package.strip() != "" else 0



    print("Employment List:", employment_list)

    print(employment_type)
    print(minimum_package)
    print(search)

    return Response({})