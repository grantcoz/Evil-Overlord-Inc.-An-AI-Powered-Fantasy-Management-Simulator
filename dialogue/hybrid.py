"""Offline hybrid dialogue baseline. No LLM claims or unvalidated mutations."""
import re

TOPICS = {
    'mordecai': [('plan','Show me a heist plan'),('mission','What is our objective?')],
    'gribble': [('merchant','What are you selling?'),('bribe','Can we bribe someone?')],
    'archibald': [('magic','Can magic help us?'),('lore','What happened to the Dark Lord?')],
    'veyra': [('scout','Can you scout the castle?'),('mission','What do you think of this job?')],
}

RESPONSES = {
    'mordecai': {'plan':'I have considered several futures. The one with a budget is particularly promising.','mission':'Acquire the crown, return to headquarters, and ideally avoid becoming a cautionary ballad.'},
    'gribble': {'merchant':'A disguise in Downtown, a discreet contact in the Underworld. All prices subject to moral flexibility.','bribe':'Forty-five gold for a contact. An outrage! I negotiated it down from fifty.'},
    'archibald': {'magic':'Twenty gold buys a bypass spell. Safety is included in the *aspirational* sense.','lore':'The former Dark Lord vanished. I have seventeen theories and precisely zero proof.'},
    'veyra': {'scout':'Fine. I found a service entrance. I was going to tell you after lunch.','mission':'Steal a crown from royalty? Subtle. I approve of the lack of subtlety.'},
}

KEYWORDS = {'plan':r'plan|route|strategy|search','mission':r'mission|crown|quest|objective','merchant':r'sell|buy|shop|goods|item','bribe':r'brib|pay|contact|guard','magic':r'magic|spell|wizard','lore':r'dark lord|disappear|history|lore','scout':r'scout|recon|stealth|entrance'}

def interpret(text):
    text=text.strip().lower()
    for intent,pattern in KEYWORDS.items():
        if re.search(pattern,text): return intent
    return 'unknown'

def respond(character, text=None, selected=None):
    intent = selected if selected in dict(TOPICS[character]) else interpret(text or '')
    answer = RESPONSES[character].get(intent)
    if not answer:
        answer = 'That is an intriguing proposal. Unfortunately, our current operating procedures do not support it yet.'
    return {'intent':intent,'validated':bool(intent in RESPONSES[character]),'reply':answer,'state_changed':False}
