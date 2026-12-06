"""Advisory public catalogue ranking; never makes admission decisions."""
import re
from app.services.multilingual import expand_query

def terms(text):
    return set(re.findall(r'[^\W_]+', expand_query(text)))

def rank_programmes(programmes, interest, limit=8):
    query = terms(interest)
    ranked = []
    for p in programmes:
        title = terms(f'{p.name} {p.school} {p.department} {p.degree}')
        detail = terms(f'{p.description} {p.specialisations} {p.outcomes}')
        matches = query & (title | detail)
        score = 3*len(query & title) + len(query & detail)
        if score:
            ranked.append((score, p.id, p, sorted(matches)))
    return [{'id':p.id,'name':p.name,'school':p.school,'fee_yearly':p.fee_yearly,'matched_terms':matches} for _,_,p,matches in sorted(ranked,key=lambda x:(-x[0],x[1]))[:limit]]
