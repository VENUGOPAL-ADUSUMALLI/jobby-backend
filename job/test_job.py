import random
from unittest.mock import Mock
from django.test import TestCase

from .exceptions import JobNotFoundException
from .models import Company, Job, Skill
from .utils import get_job_details_with_related_by_id, get_paginated_filter_jobs

import pytest

pytestmark = pytest.mark.django_db

@pytest.mark.django_db
class TestJobs:
    pytestmark = pytest.mark.django_db

    
    def setup_method(self):
        # Create a company for jobs
        self.company = Company.objects.create(name="TechCorp", logo_url="logo.png")

        # Example skill data
        skills_data = [
            {"name": "Python", "image_url": "https://example.com/python.png"},
            {"name": "Django", "image_url": "https://example.com/django.png"},
            {"name": "React", "image_url": "https://example.com/react.png"},
        ]

        employment_types_data = ["FULLTIME", "PARTTIME", "FREELANCE", "INTERNSHIP"]

        # Create Skill objects
        bulkSkillsList = [Skill(name=skill["name"], image_url=skill["image_url"]) for skill in skills_data]


        self.skills = Skill.objects.bulk_create(bulkSkillsList)

        # Create 15 jobs
        for i in range(15):
            newJob = Job.objects.create(
                title = f"Job {i}",
                description = "Sample description",
                location = "Remote",
                package_per_annum = i * 10,
                rating = 4,
                employment_type = random.choice(employment_types_data),
                company = self.company
            )
            newJob.skills.add(*self.skills)

    # Create your tests here.
    def test_ten_results_are_returned_when_no_query_is_given(self):
        # self.x()
        result, _ = get_paginated_filter_jobs()
        assert len(result) == 10

    def test_pagination_second_page(self):
        result_page_1, _ = get_paginated_filter_jobs(offset=0,limit=10)
        result_page_2, _ = get_paginated_filter_jobs(offset=10,limit=10)

        ids_page_1 = {item["id"] for item in result_page_1}
        ids_page_2 = {item["id"] for item in result_page_2}

        print("ids_page_1",ids_page_1)
        print("ids_page_2",ids_page_2)

        # Ensure no overlap between the two sets
        assert ids_page_1.isdisjoint(ids_page_2)



    def test_employment_type_filter(self):
        result, _ = get_paginated_filter_jobs(employment_list=["PARTTIME"])
        for item in result:
            assert item["employment_type"] == "PARTTIME"

        result2, _ = get_paginated_filter_jobs(employment_list=["FULLTIME"])
        for item in result2:
            assert item["employment_type"] == "FULLTIME"

        result3, _ = get_paginated_filter_jobs(employment_list=["INTERNSHIP"])
        for item in result3:
            assert item["employment_type"] == "INTERNSHIP"
        
        result4, _ = get_paginated_filter_jobs(employment_list=["FREELANCE"])
        for item in result4:
            assert item["employment_type"] == "FREELANCE"

        result5, _ = get_paginated_filter_jobs(employment_list=["INVALID"])
        assert len(result5) == 0

        filter6=["PARTTIME", "FULLTIME"]
        result6, _ = get_paginated_filter_jobs(employment_list=filter6)
        for item in result6:
            assert item["employment_type"] in filter6


    def test_minimum_package_filter(self):
        minimum_package_input = 5
        result, _ = get_paginated_filter_jobs(minimum_package=minimum_package_input)
        for item in result:
            assert item["package_per_annum"] >= minimum_package_input



    def test_search_filter(self):
        search_input = "tech"
        result, _ = get_paginated_filter_jobs(search=search_input)
        for item in result:
            assert (
                search_input.lower() in item["title"].lower()
                or search_input.lower() in item["description"].lower()
                or search_input.lower() in item["company_name"].lower()
            )

    def test_combined_filters(self):
        search_input = "Tech"
        result,_ = get_paginated_filter_jobs(
            employment_list=["FULLTIME"],
            minimum_package=50,
            search=search_input
        )
        for item in result:
            assert item["employment_type"] == "FULLTIME"
            assert item["package_per_annum"] >= 50
            assert (
                search_input.lower() in item["title"].lower()
                or search_input.lower() in item["description"].lower()
                or search_input.lower() in item["company_name"].lower()
            )
    
    def test_job_not_found(self):
        with pytest.raises(JobNotFoundException) as e:
            get_job_details_with_related_by_id(98765432)

        assert str(e.value) == "Job not found"


    def test_job_details_found(self):
        try:
            job_id = 2
            job_details_result = get_job_details_with_related_by_id(job_id)

            assert job_details_result["job_details"]["id"] == job_id
        except:
            assert False

    def test_job_fields_presence(self):
        try:
            job_id = 2
            job_details_result = get_job_details_with_related_by_id(job_id)

            assert "similar_jobs" in job_details_result
            assert "skills" in job_details_result["job_details"]
            assert len(job_details_result["job_details"]["skills"]) > 0
            assert "life_at_company" in job_details_result["job_details"] 

        except:
            assert False

