"""Illustrative global academic subject taxonomy for Arya University.

Entries describe subject families and possible credential pathways. They are not a claim
that every course is currently taught, accredited, licensed, or available in every country.
"""
from sqlalchemy.orm import Session
from app.db.models import GlobalCourseCatalogue

DOMAINS = {
"Computing & Digital Technologies": ["Computer Science", "Software Engineering", "Artificial Intelligence", "Machine Learning", "Data Science", "Cybersecurity", "Information Systems", "Cloud Computing", "Human-Computer Interaction", "Computer Networks", "Database Systems", "Game Development", "Blockchain Systems", "Quantum Computing", "Robotics", "Bioinformatics"],
"Engineering & Built Environment": ["Electrical Engineering", "Electronics Engineering", "Mechanical Engineering", "Civil Engineering", "Chemical Engineering", "Aerospace Engineering", "Biomedical Engineering", "Environmental Engineering", "Industrial Engineering", "Mechatronics", "Materials Engineering", "Automotive Engineering", "Mining Engineering", "Petroleum Engineering", "Nuclear Engineering", "Architecture", "Urban Planning", "Construction Management"],
"Natural & Physical Sciences": ["Mathematics", "Applied Mathematics", "Statistics", "Physics", "Chemistry", "Biochemistry", "Biology", "Microbiology", "Genetics", "Ecology", "Geology", "Astronomy", "Atmospheric Science", "Marine Science", "Materials Science"],
"Health & Life Sciences": ["Medicine", "Dentistry", "Nursing", "Pharmacy", "Public Health", "Physiotherapy", "Occupational Therapy", "Veterinary Medicine", "Nutrition", "Medical Laboratory Science", "Radiography", "Midwifery", "Speech and Language Therapy", "Biomedical Science", "Health Informatics"],
"Business, Economics & Management": ["Accounting", "Finance", "Economics", "Business Administration", "Marketing", "Human Resource Management", "Operations Management", "Supply Chain Management", "Entrepreneurship", "Business Analytics", "International Business", "Actuarial Science", "Hospitality Management", "Project Management", "Public Administration"],
"Law, Policy & International Affairs": ["Law", "International Law", "Human Rights", "Criminology", "Public Policy", "International Relations", "Political Science", "Security Studies", "Public Administration", "Governance"],
"Arts, Design & Creative Industries": ["Fine Arts", "Graphic Design", "Industrial Design", "Fashion Design", "Interior Design", "Animation", "Film Studies", "Music", "Theatre", "Photography", "Game Art", "Architecture and Design"],
"Humanities & Languages": ["History", "Philosophy", "Linguistics", "English Literature", "Comparative Literature", "Translation Studies", "Classical Studies", "Religious Studies", "Cultural Studies", "Archaeology"],
"Social & Behavioural Sciences": ["Psychology", "Sociology", "Anthropology", "Education", "Social Work", "Human Geography", "Development Studies", "Communication Studies", "Gender Studies", "Behavioural Economics"],
"Agriculture, Food & Environment": ["Agriculture", "Agronomy", "Horticulture", "Forestry", "Animal Science", "Food Science", "Food Technology", "Dairy Science", "Agricultural Economics", "Precision Agriculture", "Sustainability", "Climate Science"],
"Education & Professional Studies": ["Early Childhood Education", "Primary Education", "Secondary Education", "Special Education", "Educational Leadership", "Curriculum Studies", "Library and Information Science", "Learning Sciences", "Vocational Education"],
"Media, Information & Communication": ["Journalism", "Digital Media", "Public Relations", "Advertising", "Media Production", "Strategic Communication", "Information Management", "Library Science", "Digital Humanities"],
}
LEVELS = ["Short course", "Certificate", "Diploma", "Undergraduate", "Postgraduate", "Doctoral", "Professional development"]
PATHWAYS = "Short course|Certificate|Diploma|Associate degree|Bachelor degree|Master degree|Doctoral research|Professional development"

def seed_global_course_catalogue(db: Session):
    existing = {x.code for x in db.query(GlobalCourseCatalogue.code).all()}
    rows=[]
    for discipline, subjects in DOMAINS.items():
        for subject in subjects:
            code = "ARYA-" + "-".join(discipline.upper().replace("&", "AND").split())[:18] + "-" + "-".join(subject.upper().replace("&", "AND").replace("'", "").split())[:48]
            if code in existing: continue
            rows.append(GlobalCourseCatalogue(code=code, title=subject, discipline=discipline, subdiscipline=subject, academic_level="Multi-level", credential_pathways=PATHWAYS, delivery_modes="On-campus|Online|Hybrid|Blended", languages="English|Multilingual (where supported)", region_tags="Global taxonomy; local recognition varies", description=f"Global subject-family entry for {subject}. Specific courses, credit values, admissions rules, professional recognition and delivery availability require an approved programme specification and jurisdictional review.", catalogue_status="taxonomy", verified_offering=False, published=True))
    if rows:
        db.add_all(rows); db.commit()
    return len(rows)
