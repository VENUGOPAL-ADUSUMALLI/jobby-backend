import json
from pathlib import Path
from django.db import transaction
from job.models import Company, Job, Skill



def load_data():
    BASE_DIR = Path(__file__).resolve().parent 

    with open(BASE_DIR/"companies.json") as f:
        companies_data = json.load(f)

    with open(BASE_DIR/"skills.json") as f:
        skills_data = json.load(f)

    with open(BASE_DIR/"jobs.json") as f:
        jobs_data = json.load(f)

    # Use transaction for atomic inserts
    with transaction.atomic():
        # Create companies
        company_map = {}
        for c in companies_data:
            company, _ = Company.objects.get_or_create(
                name=c["name"],
                defaults={
                    "logo_url": c["logo_url"],
                    "website_url": c["website_url"],
                    "life_at_description": c["life_at_description"],
                    "life_at_image_url": c["life_at_image_url"],
                },
            )
            company_map[c["name"]] = company

        # Create skills
        skill_map = {}
        for s in skills_data:
            skill, _ = Skill.objects.get_or_create(
                name=s["name"],
                defaults={"image_url": s["image_url"]},
            )
            skill_map[s["name"]] = skill

        # Create jobs
        for j in jobs_data:
            company = company_map.get(j["company"])
            job = Job.objects.create(
                title=j["title"],
                description=j["description"],
                location=j["location"],
                package_per_annum=j["package_per_annum"],
                rating=j["rating"],
                employment_type=j["employment_type"],
                company=company,
            )

            # Add skills (many-to-many)
            for skill_name in j["skills"]:
                skill = skill_map.get(skill_name)
                if skill:
                    job.skills.add(skill)

    print("✅ Data loaded successfully")
