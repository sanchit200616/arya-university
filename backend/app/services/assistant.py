from app.db.models import Programme

COMMON_DOCUMENTS = [
    "Class 10 marksheet", "Class 12 marksheet or qualifying certificate",
    "Recent passport-size photograph", "Government-issued identity proof",
    "Entrance examination scorecard (if applicable)", "Category / reservation certificate (if applicable)",
    "Transfer or migration certificate (when required)"
]

def reply(message: str, language: str, programmes: list[Programme]):
    q = " ".join((message or "").lower().split())
    hi = language.lower() in {"hi", "hinglish"}
    def out(en, hindi=None):
        text = hindi if hi and hindi else en
        return (text if "Arya University" in text else "Arya University: " + text) + " This assistant can help you with admissions guidance."

    matches = []
    for p in programmes:
        hay = f"{p.name} {p.department} {p.school} {p.degree} {p.specialisations}".lower()
        terms = [x for x in q.replace(",", " ").split() if len(x) >= 3]
        score = sum(1 for x in terms if x in hay)
        if score:
            matches.append((score, p))
    matches.sort(key=lambda x: (-x[0], x[1].name))

    if any(x in q for x in ["document", "certificate", "marksheet", "दस्तावेज"]):
        return out("Typical application documents include: " + "; ".join(COMMON_DOCUMENTS) + ". Exact requirements depend on the programme and must be confirmed in the official admission instructions.", "आमतौर पर आवेदन के लिए कक्षा 10 और 12 की मार्कशीट, फोटो, पहचान प्रमाण, लागू होने पर प्रवेश परीक्षा स्कोरकार्ड और श्रेणी प्रमाणपत्र चाहिए। सही सूची कार्यक्रम के अनुसार आधिकारिक निर्देशों से जाँचें।")
    if any(x in q for x in ["scholarship", "financial aid", "छात्रवृत्ति"]):
        return out("Scholarship availability and awards are not yet configured as an approved policy in this public demo. Contact admissions for verified criteria. The current demo's application estimate is not an offer.", "इस सार्वजनिक डेमो में छात्रवृत्ति नीति अभी आधिकारिक रूप से कॉन्फ़िगर नहीं है। प्रमाणित जानकारी के लिए प्रवेश कार्यालय से संपर्क करें।")
    if any(x in q for x in ["fee", "fees", "tuition", "फीस"]):
        if matches:
            p = matches[0][1]
            return out(f"{p.name}: illustrative annual tuition is ₹{p.fee_yearly:,}. Additional indicative fee components are not included in this chat response. Open the programme detail page for the component breakdown. These are demo values, not an approved fee schedule.")
        return out("Fees differ by programme. Open Programmes, select a programme and review its annual tuition and indicative component breakdown. All current values are illustrative demo data.")
    if any(x in q for x in ["apply", "application", "admission process", "आवेदन"]):
        return out("To apply: open Admissions → Start your application, sign in or create an account, complete the applicant form, choose a programme and submit. You can then track the application in the Applicant Portal. Check eligibility before applying. This is a demonstration workflow.")
    if any(x in q for x in ["eligib", "percentage", "criteria", "पात्र"]):
        return out("Use the Eligibility page to select a programme and enter your qualifying percentage and subjects. The result is based on illustrative configured rules and is not an official admission decision.")
    if any(x in q for x in ["programme", "course", "degree", "btech", "b.tech", "bca", "mba", "law", "engineering"]):
        if matches:
            rows = [f"{p.name} ({p.degree}) — indicative tuition ₹{p.fee_yearly:,}/year" for _, p in matches[:5]]
            return out("Here are the closest catalogue matches:\n" + "\n".join(rows) + "\nOpen a programme for duration, specialisations and fee components. Engineering pathways include Full Stack Development, AI & ML and Cyber Security.")
        return out("The catalogue includes engineering and technology, computer applications, management, law, health and allied sciences, basic sciences, design and architecture, agriculture, media, humanities and hospitality.")
    if any(x in q for x in ["hello", "hi", "namaste", "नमस्ते"]):
        return out("Hello! I can help you explore programmes, compare indicative fees, understand the application process, check configured eligibility rules and review typical document requirements.", "नमस्ते! मैं आपको कार्यक्रम, अनुमानित फीस, आवेदन प्रक्रिया, पात्रता और दस्तावेज़ों के बारे में जानकारी दे सकता हूँ।")
    return out("I can help with programme discovery, programme-specific indicative fees, eligibility guidance, typical documents, scholarships information and application steps. Ask a specific question or mention a programme name. Note: this public edition uses a local deterministic guidance engine, not a generative LLM.")
