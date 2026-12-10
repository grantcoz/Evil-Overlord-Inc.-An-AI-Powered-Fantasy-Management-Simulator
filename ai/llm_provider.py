"""Local-first dialogue generation; no game-state mutation."""
import json, os
from urllib.request import Request, urlopen

def generate(messages, name):
    provider=os.getenv('LLM_PROVIDER','ollama')
    if provider=='ollama':
        model=os.getenv('OLLAMA_MODEL','qwen3:4b')
        payload={'model':model,'messages':messages,'stream':False,'think':False,
                 'format':{'type':'object','properties':{'reply':{'type':'string'},'emotion':{'type':'string'}},'required':['reply','emotion'],'additionalProperties':False},'options':{'temperature':0.7,'num_predict':1024,'num_ctx':4096}}
        request=Request('http://127.0.0.1:11434/api/chat',data=json.dumps(payload).encode(),
                        headers={'Content-Type':'application/json'})
        with urlopen(request,timeout=90) as response:
            data=json.loads(response.read())
            content=data['message'].get('content','')
            if not content.strip(): raise ValueError('Ollama returned empty dialogue; finish reason: '+str(data.get('done_reason','unknown')))
            return content, 'Ollama · '+model
    if provider=='openai':
        from openai import OpenAI
        model=os.getenv('MODEL_'+name.upper(),os.getenv('OPENAI_MODEL','gpt-4o-mini'))
        r=OpenAI(timeout=30,max_retries=0).chat.completions.create(
            model=model,messages=messages,response_format={'type':'json_object'})
        return r.choices[0].message.content, 'OpenAI · '+model
    raise ValueError('Unknown dialogue provider')
