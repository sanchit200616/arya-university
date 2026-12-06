from types import SimpleNamespace
from app.services.discovery_upgrade import rank_programmes

def programme(id,name):
    return SimpleNamespace(id=id,name=name,school='School',department='',degree='',description='',specialisations='',outcomes='',fee_yearly=100)

def test_multilingual_ranking():
    assert rank_programmes([programme(1,'History'),programme(2,'Computer Science')],'informatik')[0]['id']==2

def test_no_match():
    assert rank_programmes([programme(1,'History')],'zzzz')==[]

def test_limit():
    assert len(rank_programmes([programme(i,'Computer Science') for i in range(20)],'coding'))==8
