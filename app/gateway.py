"""Stateless adapters. Configuration comes only from the active request."""
import json,re
from urllib.parse import urlsplit,quote
ENDPOINTS={
    'deepseek':'https://api.deepseek.com/chat/completions',
    'openai':'https://api.openai.com/v1/chat/completions',
    'responses':'https://api.openai.com/v1/responses',
    'anthropic':'https://api.anthropic.com/v1/messages',
    'gemini':'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
    'ollama':'http://127.0.0.1:11434/api/chat',
    'local':'http://127.0.0.1:1234/v1/chat/completions'
}
FORMATS={'chat','responses','anthropic','gemini','ollama','json'}

def endpoint(raw,model):
    if not isinstance(raw,str) or not 1<=len(raw)<=1200 or not raw.isascii() or re.search(r'[\x00-\x20\x7f\\#]',raw):
        raise ValueError('Use a full ASCII endpoint URL without spaces, fragments or credentials.')
    if '{model}' in raw:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}',model):
            raise ValueError('Use a model ID without slashes for this URL template.')
        if len(raw.split('/',3))<4 or '{model}' in raw.split('/',3)[2]:
            raise ValueError('Place the model placeholder in the path.')
        raw=raw.replace('{model}',quote(model,safe='-._'))
    try:
        u=urlsplit(raw)
        if u.port==0:raise ValueError()
    except ValueError:raise ValueError('Check endpoint and port.') from None
    local=u.hostname in ('localhost','127.0.0.1','::1')
    if not u.hostname or '@' in u.netloc or '%' in u.netloc or not u.path.startswith('/') or any(c in raw for c in '{}') or (u.query and not re.fullmatch(r'api-version=[a-zA-Z0-9_.-]+',u.query)):
        raise ValueError('Use the full endpoint path. Put keys in the key field. Only an api-version query is supported.')
    if u.scheme!='https' and not(local and u.scheme=='http'):
        raise ValueError('Use HTTPS for remote providers. HTTP is supported on loopback only.')
    return raw,local

def template(raw,model,system,message):
    if not isinstance(raw,str) or len(raw)>12000:raise ValueError('Use a short JSON request template.')
    try:
        obj=json.loads(raw)
        if not isinstance(obj,dict):raise ValueError()
        seen=set()
        def place(x):
            if isinstance(x,list):return [place(v) for v in x]
            if isinstance(x,dict):return {k:place(v) for k,v in x.items()}
            if isinstance(x,str):
                def slot(m):
                    seen.add(m[1])
                    return dict(model=model,system=system,message=message)[m[1]]
                return re.sub(r'\{(model|system|message)\}',slot,x)
            return x
        result=place(obj)
        json.dumps(result,allow_nan=False)
    except (RecursionError,ValueError,TypeError):
        raise ValueError('Enter a valid JSON object as the request template.') from None
    if not {'message','system'}<=seen:raise ValueError('The JSON values must include both {message} and {system}.')
    return result

def prepare(d,system):
    name=d.get('provider')
    if d.get('approved') is not True or not isinstance(name,str) or name not in (*ENDPOINTS,'custom'):
        raise ValueError('Review and authorize the displayed request first.')
    if not isinstance(d.get('model'),str) or not isinstance(d.get('message'),str):
        raise ValueError('Provide a model name and message.')
    model=d['model'].strip()
    msg=d['message'].strip()
    if not 0<len(model)<=120 or not 0<len(msg)<=40000:raise ValueError('Provide a model ID and a message of up to 40,000 characters.')
    custom=name=='custom'
    wire=d.get('wire') if custom else name if name in FORMATS else 'chat'
    if not isinstance(wire,str) or wire not in FORMATS:raise ValueError('Choose a supported request format.')
    url,local=endpoint(d.get('endpoint') if custom else ENDPOINTS[name],model)
    auth=d.get('auth') if custom else {'local':'none','ollama':'none','anthropic':'x-api-key','gemini':'x-goog-api-key'}.get(name,'bearer')
    headers={'Content-Type':'application/json','Accept':'application/json'}
    key=''
    if auth!='none':
        key=d.get('key')
        key=key.strip() if isinstance(key,str) else ''
        if not 1<=len(key)<=8000 or not key.isascii() or not key.isprintable() or ' ' in key:raise ValueError('Enter a valid API key for this request.')
        if auth=='bearer':headers['Authorization']='Bearer '+key
        elif auth in ('x-api-key','api-key','x-goog-api-key'):headers[auth]=key
        elif auth=='header' and isinstance(d.get('header'),str) and re.fullmatch(r'(?i)X-[a-z0-9-]{1,70}',d['header']):
            headers[d['header']]=key
        else:raise ValueError('Choose an authentication method or an X- header name.')
    elif not local:raise ValueError('Key-free connections are available on loopback only.')
    path=''
    if wire=='json':
        path=d.get('responsePath','')
        if not isinstance(path,str) or not re.fullmatch(r'[\w-]+(?:\.[\w-]+){0,15}',path):raise ValueError('Enter a dotted response path such as items.0.text.')
        body=template(d.get('template'),model,system,msg)
    elif wire=='anthropic':
        headers['anthropic-version']='2023-06-01'
        body=dict(model=model,system=system,max_tokens=4096,messages=[dict(role='user',content=msg)])
    elif wire=='gemini':
        body={'systemInstruction':{'parts':[{'text':system}]},'contents':[{'role':'user','parts':[{'text':msg}]}]}
    elif wire=='responses':
        body=dict(model=model,instructions=system,input=msg,store=False)
    else:
        body=dict(model=model,messages=[dict(role='system',content=system),dict(role='user',content=msg)],stream=False)
    if key and len(key)>=8 and any(key in v for v in [url,model,msg,str(d.get('template','')),path]):
        raise ValueError('Remove the credential from all fields except the API key field.')
    return url,local,headers,body,wire,path,key

def parse(obj,wire,path,model,key):
    def blocks(items):
        if not isinstance(items,list):raise ValueError()
        visible=[]
        for item in items:
            if not isinstance(item,dict):raise ValueError()
            if item.get('thought') or item.get('type') not in ('text','output_text',None):continue
            if 'text' not in item and 'type' not in item:continue
            if not isinstance(item.get('text'),str):raise ValueError()
            visible.append(item['text'])
        return '\n'.join(visible)
    # Some compatible servers omit the reason. An explicit pending, failed
    # or unknown result must never become a completed conversation turn.
    def unfinished(row,field,complete):
        if field not in row:return False
        value=row[field]
        return not isinstance(value,str) or value.strip().lower() not in complete
    if not isinstance(obj,dict) and not (wire=='json' and isinstance(obj,list)):raise ValueError()
    envelope=obj if isinstance(obj,dict) else {}
    if envelope.get('error'):raise ValueError()
    usage=envelope.get('usage') or envelope.get('usageMetadata') or {}
    if not isinstance(usage,dict):usage={}
    count=usage.get('total_tokens',usage.get('totalTokenCount'))
    if all(type(usage.get(x)) is int and usage[x]>=0 for x in ('input_tokens','output_tokens')):count=usage['input_tokens']+usage['output_tokens']
    incomplete=False
    if wire=='ollama':
        text=obj['message']['content']
        incomplete=obj.get('done',True) is not True or unfinished(obj,'done_reason',('stop',))
    elif wire=='gemini':
        candidate=obj['candidates'][0]
        text=blocks(candidate['content']['parts'])
        incomplete=unfinished(candidate,'finishReason',('stop',))
    elif wire=='anthropic':
        text=blocks(obj['content'])
        incomplete=unfinished(obj,'stop_reason',('end_turn','stop_sequence'))
    elif wire=='responses':
        messages=[row for row in obj['output'] if row.get('type')=='message']
        text='\n'.join(blocks(row.get('content',[])) for row in messages)
        incomplete=bool(obj.get('incomplete_details')) or any(unfinished(row,'status',('completed',)) for row in [obj,*messages])
    elif wire=='json':
        text=obj
        for part in path.split('.'):
            if isinstance(text,list) and part.isdecimal():text=text[int(part)]
            elif isinstance(text,dict):text=text[part]
            else:raise ValueError()
        incomplete=envelope.get('incomplete') is True or envelope.get('status') in ('incomplete','failed','cancelled','error')
    else:
        choice=obj['choices'][0]
        text=choice['message']['content']
        incomplete=unfinished(choice,'finish_reason',('stop','end_turn','stop_sequence','completed','eos','eos_token'))
        if choice['message'].get('tool_calls') or choice['message'].get('function_call'):incomplete=True
        if isinstance(text,list):text=blocks(text)
    if not isinstance(text,str) or not text.strip():raise ValueError()
    name=envelope.get('model') or envelope.get('modelVersion')
    if not isinstance(name,str) or not name.strip():name=model
    if key and (key in text or key in name):raise ValueError()
    # Reject unpaired Unicode surrogates before returning a UTF-8 response.
    text.encode('utf-8')
    name.encode('utf-8')
    result=dict(answer=text.strip(),model=name,usage=count if type(count) is int and count>=0 else None)
    if incomplete:result['incomplete']=True
    return result

