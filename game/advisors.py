"""Offline, inspectable Bayesian negotiation and local lore retrieval."""
import re
from math import comb
LORE = {
 'succession':'The succession ritual summoned the player by accident. The former Dark Lord disappeared; the cause is unknown.',
 'wards':'Archibald can prepare a magical bypass in the Mages Quarter for 20 gold. Experimental magic is unreliable.',
 'castle':'Veyra can scout a service entrance from the Main Square. A friendly guard can also grant access.',
 'merchant':'Gribble sells a disguise in Downtown. A criminal contact costs 45 gold.',
 'tavern':'The Crooked Tankard is frequented by castle guards. Helping a guard can earn a favor.',
}
def retrieve(question):
    tokens=set(re.findall(r'\w+',question.lower()))-{'the','a','is','what','can','i','how','to','about','me'}
    ranked=sorted(((len(tokens & set(re.findall(r'\w+',v.lower()))),k,v) for k,v in LORE.items()),reverse=True)
    return [(k,v) for score,k,v in ranked[:2] if score>0]

def negotiate(offer, accepted=0, rejected=0):
    # Beta-Bernoulli posterior predictive for willingness to accept at this price tier.
    a,b=(2,5) if offer<25 else (4,3) if offer<30 else (8,2)
    p=(a+accepted)/(a+b+accepted+rejected)
    return {'alpha':a+accepted,'beta':b+rejected,'probability':p,'expected_profit':p*(offer-12)}
