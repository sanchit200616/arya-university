"""Local, privacy-preserving concept expansion; not a neural translator."""
import unicodedata
import re
CONCEPTS = {
 "computer science software programming": ["coding", "informatique", "informática", "informatik", "计算机", "برمجة", "कंप्यूटर"],
 "business management finance": ["commerce", "negocios", "gestion", "wirtschaft", "商业", "إدارة", "व्यवसाय"],
 "engineering technology": ["ingeniería", "ingénierie", "ingenieurwesen", "工程", "هندسة", "इंजीनियरिंग"],
 "admission application apply": ["admission", "apply", "admissions", "प्रवेश", "आवेदन", "दाखिला", "dakhila", "admisión", "inscripción", "admission", "bewerbung", "zulassung", "قبول", "داخلہ", "申请", "入学"],
 "fees tuition scholarship": ["fees", "fee", "tuition", "scholarship", "फीस", "शुल्क", "छात्रवृत्ति", "frais", "bourse", "matrícula", "beca", "gebühren", "stipendium", "رسوم", "فیس", "学费", "奖学金"],
 "documents certificate transcripts": ["documents", "certificate", "marksheet", "दस्तावेज", "प्रमाणपत्र", "documentos", "certificado", "documents", "zeugnis", "وثائق", "دستاویز", "文件", "证书"],
 "international visa passport": ["international", "visa", "passport", "विदेशी", "वीजा", "internacional", "étranger", "ausland", "تأشيرة", "国际", "签证"],
 "student support accessibility library": ["support", "library", "accessibility", "सहायता", "पुस्तकालय", "biblioteca", "bibliothèque", "bibliothek", "مكتبة", "图书馆"],
 "research innovation": ["research", "innovation", "अनुसंधान", "investigación", "recherche", "forschung", "بحث", "研究"],
 "eligibility criteria percentage": ["eligibility", "criteria", "percentage", "पात्रता", "योग्यता", "elegibilidad", "admissibilité", "voraussetzungen", "أهلية", "اہلیت", "资格"],
}
def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()
def expand_query(text):
    q = normalize(text)
    concepts = []
    for canonical, aliases in CONCEPTS.items():
        if any((re.search(r"(?<!\w)" + re.escape(normalize(a)) + r"(?!\w)", q) if a.isascii() else normalize(a) in q) for a in aliases):
            concepts.append(canonical)
    return " ".join([q, *concepts])
def detect_language(text):
    for pattern, lang in [(r"[\u0900-\u097f]", "hi"), (r"[\u0600-\u06ff]", "ar"), (r"[\u4e00-\u9fff]", "zh")]:
        if re.search(pattern, text): return lang
    return "en"
