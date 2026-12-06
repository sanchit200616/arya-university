from sqlalchemy.orm import Session
from app.db.models import Programme

CATALOGUE = [
("SOET-CSE","School of Engineering & Technology","Computer Science & Engineering","B.Tech","AI & Machine Learning|Data Science|Cyber Security|Full Stack Development|Cloud Computing|Gaming & Game Development|AR/VR/XR|Blockchain & Web3|DevOps|Generative AI|NLP & LLM Engineering|MLOps|Computer Vision|Quantum Computing",60),
("SOET-ECE","School of Engineering & Technology","Electronics & Communication","B.Tech","VLSI Design|Embedded Systems & IoT|5G/6G Networks|Robotics & Automation|Semiconductor Engineering",60),
("SOET-MECH","School of Engineering & Technology","Mechanical Engineering","B.Tech","Electric Vehicles|Mechatronics|CAD/CAM & 3D Printing|Thermal Systems|Industrial Automation",60),
("SOET-CIVIL","School of Engineering & Technology","Civil Engineering","B.Tech","Smart Infrastructure|Structural Engineering|Geotechnical|Environmental & Green Technology|Construction Technology",60),
("SOET-AERO","School of Engineering & Technology","Aerospace & Aviation","B.Tech","Avionics|Drone Technology & UAV|Space Technology|Aviation Systems",60),
("SOET-BIO","School of Engineering & Technology","Biotechnology & Chemical Engineering","B.Tech","Industrial Biotechnology|Process Automation|Nanotechnology|Bioprocess Engineering",60),
("SOCA-BCA","School of Computer Applications","Computer Applications","BCA","Cloud Application Development|AI & Data Analytics|Web3 & FinTech|Mobile Applications|Software Engineering",120),
("SOB-BBA","School of Business & Management","Management Studies","BBA","Finance|Marketing|HR|Business Analytics|FinTech|Logistics & Supply Chain|Entrepreneurship",180),
("SOB-MBA","School of Business & Management","Management Studies","MBA","Business Analytics|FinTech|Marketing|HR|Global Supply Chain|Product Management",180),
("LAW-BA","School of Law & Legal Studies","Integrated & PG Law","BA LL.B (Hons)","Corporate Law|Technology & Cyber Law|Constitutional Law|IPR|Criminal Justice",120),
("HEALTH-BPHARM","School of Health & Allied Sciences","Pharmacy","B.Pharm","Pharmaceutics|Pharmacology|Regulatory Affairs|Pharmacovigilance",100),
("HEALTH-BPT","School of Health & Allied Sciences","Physiotherapy & Paramedical","BPT","Neuro Physiotherapy|Orthopaedic Physiotherapy|Sports Rehabilitation",100),
("HEALTH-NURS","School of Health & Allied Sciences","Nursing","B.Sc Nursing","Critical Care|Paediatrics|Community Health",100),
("SCI-BSC","School of Basic & Applied Sciences","Physics, Chemistry, Mathematics & Life Sciences","B.Sc (Hons)","Applied Physics|Materials Science|Industrial Chemistry|Statistics & Data|Life Sciences",120),
("DES-BDES","School of Design, Architecture & Planning","Design & Fine Arts","B.Des","UI/UX Design|Product Design|Fashion & Textile|Interior Architecture|Animation",90),
("ARCH-BARCH","School of Design, Architecture & Planning","Architecture & Planning","B.Arch","Sustainable Architecture|Urban & Regional Planning|Smart Cities",80),
("AGRI-BSC","School of Agriculture & Environment","Agricultural Sciences","B.Sc (Hons) Agriculture","Agronomy|Horticulture|Precision Farming & Drone Agriculture|Agri Analytics",120),
("MEDIA-BA","School of Media, Film & Humanities","Journalism & Mass Communication","BA-JMC","Digital Journalism|Advertising & PR|Film Direction & VFX|Content Production",100),
("HUM-BA","School of Media, Film & Humanities","Humanities & Liberal Arts","BA (Hons)","Psychology|English Literature|International Relations|Economics",100),
("HOSP-BHM","School of Hospitality & Tourism","Hospitality & Culinary Arts","BHMCT","Hotel Administration|Culinary Arts|Event Management|Tourism Management",100),
]

# Illustrative annual tuition by programme code (INR). Replace with verified institutional fee schedules.
TUITION_BY_CODE = {
    "SOET-CSE": 225000, "SOET-ECE": 210000, "SOET-MECH": 195000,
    "SOET-CIVIL": 185000, "SOET-AERO": 275000, "SOET-BIO": 230000,
    "SOCA-BCA": 145000, "SOB-BBA": 165000, "SOB-MBA": 245000,
    "LAW-BA": 190000, "HEALTH-BPHARM": 185000, "HEALTH-BPT": 175000,
    "HEALTH-NURS": 160000, "SCI-BSC": 135000, "DES-BDES": 210000,
    "ARCH-BARCH": 220000, "AGRI-BSC": 155000, "MEDIA-BA": 150000,
    "HUM-BA": 125000, "HOSP-BHM": 180000,
}

FEE_COMPONENTS = {
    "SOET-CSE": {"tuition": 225000, "lab": 18000, "library": 5000, "exam": 4000},
    "SOET-ECE": {"tuition": 210000, "lab": 22000, "library": 5000, "exam": 4000},
    "SOET-MECH": {"tuition": 195000, "lab": 25000, "library": 5000, "exam": 4000},
    "SOET-CIVIL": {"tuition": 185000, "lab": 18000, "library": 5000, "exam": 4000},
    "SOET-AERO": {"tuition": 275000, "lab": 35000, "library": 6000, "exam": 5000},
    "SOET-BIO": {"tuition": 230000, "lab": 30000, "library": 5000, "exam": 4500},
    "SOCA-BCA": {"tuition": 145000, "lab": 12000, "library": 5000, "exam": 3500},
    "SOB-BBA": {"tuition": 165000, "activity": 7000, "library": 5000, "exam": 3500},
    "SOB-MBA": {"tuition": 245000, "activity": 10000, "library": 6000, "exam": 5000},
    "LAW-BA": {"tuition": 190000, "moot_court": 12000, "library": 7000, "exam": 4000},
    "HEALTH-BPHARM": {"tuition": 185000, "lab": 22000, "clinical": 8000, "exam": 4000},
    "HEALTH-BPT": {"tuition": 175000, "lab": 15000, "clinical": 18000, "exam": 4000},
    "HEALTH-NURS": {"tuition": 160000, "lab": 14000, "clinical": 22000, "exam": 4000},
    "SCI-BSC": {"tuition": 135000, "lab": 18000, "library": 5000, "exam": 3500},
    "DES-BDES": {"tuition": 210000, "studio": 28000, "materials": 12000, "exam": 4000},
    "ARCH-BARCH": {"tuition": 220000, "studio": 30000, "materials": 10000, "exam": 5000},
    "AGRI-BSC": {"tuition": 155000, "lab": 12000, "fieldwork": 15000, "exam": 3500},
    "MEDIA-BA": {"tuition": 150000, "studio": 18000, "equipment": 10000, "exam": 3500},
    "HUM-BA": {"tuition": 125000, "library": 6000, "activity": 5000, "exam": 3000},
    "HOSP-BHM": {"tuition": 180000, "lab": 15000, "training": 18000, "exam": 4000},
}

def seed_catalogue(db: Session):
    if db.query(Programme).count(): return
    for code, school, dept, degree, specs, intake in CATALOGUE:
        p=Programme(code=code, school=school, department=dept, name=f"{degree} in {dept}", degree=degree, duration_years=4 if degree in ("B.Tech","BCA","BBA","B.Pharm","BPT","B.Sc Nursing","B.Des","B.Arch","B.Sc (Hons)","BHMCT","BA-JMC","BA (Hons)") else 5, fee_yearly=TUITION_BY_CODE.get(code, 150000), intake=intake, min_percentage=60 if degree=="B.Tech" else 50, required_subjects="Physics|Mathematics" if degree=="B.Tech" else "", entrance="JEE Main / AUEE / University Entrance Test" if degree=="B.Tech" else "University Entrance / Merit", specialisations=specs, outcomes="Industry roles|Higher studies|Research|Entrepreneurship", description=f"Industry-integrated {degree} programme offered by the {school}.")
        db.add(p)
    db.commit()
