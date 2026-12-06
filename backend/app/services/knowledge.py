"""Seeded, explicitly illustrative public knowledge base for Arya University."""
from app.db.models import KnowledgeArticle, FacultyProfile, ResearchProject, PlacementOutcome

ARTICLES = [
    ("admissions-process", "Admissions process", "admissions", "Explore programmes, create an applicant account, submit an application, upload required documents and follow its status in the applicant portal. Eligibility rules and dates in this public edition are illustrative and must be confirmed against the institution's approved prospectus."),
    ("documents-checklist", "Typical application documents", "documents", "Typical documents may include Class 10 and 12 marksheets or qualifying certificates, recent photograph, government identity proof, entrance examination scorecard when applicable, category certificate when applicable, and transfer or migration certificate when required. Programme-specific requirements may differ."),
    ("fees-and-scholarships", "Fees and scholarships", "fees", "Programme fees shown in this public demonstration are illustrative values only. They are not an approved fee schedule, invoice or offer. Scholarship estimates are also illustrative and do not guarantee an award. Confirm amounts and eligibility with the authorised admissions office."),
    ("international-applicants", "International applicants", "international", "International applicants should prepare academic transcripts, passport identity page, proof of English proficiency where required, visa documentation and certified translations where applicable. This portal does not yet perform country-specific credential equivalency or immigration checks; contact admissions for a verified checklist."),
    ("student-support", "Student support and campus services", "student-life", "The proposed student experience includes academic advising, library and digital learning resources, clubs, career guidance, accessibility support and wellbeing services. Availability and operating arrangements must be confirmed before launch."),
    ("research-integrity", "Research and innovation", "research", "The public concept includes interdisciplinary work in AI, robotics, sustainability, health technologies, business and social sciences. Entries shown as proposed are concept examples, not claims of funded or active research programmes."),
]

FACULTY = [
    ("Demo Faculty Profile — Engineering", "Illustrative Faculty Profile", "School of Engineering & Technology", "Computer Science & Engineering", "AI; data science; software systems", "Demonstration directory entry. Replace with a verified faculty member profile and approved biography before public institutional launch."),
    ("Demo Faculty Profile — Business", "Illustrative Faculty Profile", "School of Business & Management", "Management Studies", "Finance; entrepreneurship; analytics", "Demonstration directory entry. Replace with a verified faculty member profile and approved biography before public institutional launch."),
    ("Demo Faculty Profile — Law", "Illustrative Faculty Profile", "School of Law & Legal Studies", "Legal Studies", "Technology law; public policy; IPR", "Demonstration directory entry. Replace with a verified faculty member profile and approved biography before public institutional launch."),
    ("Demo Faculty Profile — Sciences", "Illustrative Faculty Profile", "School of Basic & Applied Sciences", "Applied Sciences", "Materials; statistics; life sciences", "Demonstration directory entry. Replace with a verified faculty member profile and approved biography before public institutional launch."),
]

RESEARCH = [
    ("Responsible AI and Human-Centred Systems", "Centre for AI & Data Systems", "Artificial Intelligence", "A proposed interdisciplinary theme covering trustworthy machine learning, language technologies, data governance and human-centred evaluation.", "Proposed"),
    ("Robotics, Embedded Intelligence and Automation", "Centre for Robotics & Intelligent Systems", "Engineering", "A proposed theme exploring robotics, embedded systems, sensing, control and industrial automation.", "Proposed"),
    ("Climate Resilience and Sustainable Infrastructure", "Centre for Sustainability", "Sustainability", "A proposed theme connecting environmental science, resilient infrastructure, materials and data-informed planning.", "Proposed"),
    ("Digital Health and Assistive Technologies", "Centre for Health Innovation", "Health Technology", "A proposed theme for responsible digital health tools, rehabilitation technology and assistive systems.", "Proposed"),
]

PLACEMENTS = [
    ("Engineering & Technology", "Placement rate", "Not published", "Not available"),
    ("Business & Management", "Placement rate", "Not published", "Not available"),
    ("All programmes", "Highest package", "Not published", "Not available"),
    ("All programmes", "Recruiter partners", "Not published", "Not available"),
]

def seed_knowledge(db):
    if not db.query(KnowledgeArticle).count():
        db.add_all([KnowledgeArticle(slug=s,title=t,category=c,content=x) for s,t,c,x in ARTICLES])
    if not db.query(FacultyProfile).count():
        db.add_all([FacultyProfile(name=n,designation=d,school=s,department=dept,expertise=e,bio=b,is_demo=True) for n,d,s,dept,e,b in FACULTY])
    if not db.query(ResearchProject).count():
        db.add_all([ResearchProject(title=t,centre=c,domain=d,summary=s,status=st,is_demo=True) for t,c,d,s,st in RESEARCH])
    if not db.query(PlacementOutcome).count():
        db.add_all([PlacementOutcome(programme_group=g,metric=m,value=v,reporting_period=p,is_demo=True) for g,m,v,p in PLACEMENTS])
    db.commit()
