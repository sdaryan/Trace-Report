"""Explicit, aggregate-only interface. No automatic plugin discovery or IO."""
from dataclasses import dataclass, asdict
import json
import os
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler


@dataclass(frozen=True, slots=True)
class Counts:
    paths: int
    lots: int

    def __post_init__(self):
        if any(type(v) is not int or not 0 <= v <= 10**9 for v in (self.paths,self.lots)):
            raise ValueError('Expected two nonnegative counts')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post(url, headers, data):
    request = Request(url, json.dumps(data).encode(), {'Content-Type':'application/json', **headers})
    with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=30) as response:
        body = response.read(65537)
        if len(body)>65536:
            raise ValueError('Oversized response')
        return json.loads(body)


ENDPOINTS = {
    'openai': ('https://api.openai.com/v1/chat/completions','OPENAI_API_KEY'),
    'claude': ('https://api.anthropic.com/v1/messages','ANTHROPIC_API_KEY'),
    'huggingface': ('https://router.huggingface.co/v1/chat/completions','HF_TOKEN'),
    'ollama': ('http://127.0.0.1:11434/api/chat',None),
    'hf-local': ('http://127.0.0.1:8000/v1/chat/completions',None),
}


def enrich(counts, provider='offline', *, allow_cloud=False, transport=post):
    if type(counts) is not Counts:
        raise TypeError('Counts only')
    if callable(provider):
        return provider(counts)
    if provider == 'offline':
        return f'{counts.paths} recorded paths across {counts.lots} product lots.'
    url, key = ENDPOINTS[provider]
    if key and allow_cloud is not True:
        raise PermissionError('Explicit cloud consent required')
    model = os.environ.get('TRACE_MODEL')
    if not model or (key and not os.environ.get(key)):
        raise ValueError('Missing model or credentials')
    prompt = 'Summarize these counts without drawing conclusions about safety: '+json.dumps(asdict(counts))
    data = {'model':model,'messages':[{'role':'user','content':prompt}]}
    headers = {}
    if provider == 'claude':
        headers = {'x-api-key':os.environ[key], 'anthropic-version':'2023-06-01'}
        data['max_tokens'] = 200
    elif provider == 'ollama':
        data['stream'] = False
        data['options'] = {'num_predict':200}
    else:
        if key:
            headers['Authorization'] = 'Bearer '+os.environ[key]
        data['max_completion_tokens' if provider=='openai' else 'max_tokens'] = 200
    result = transport(url,headers,data)
    if provider == 'claude':
        text = result['content'][0]['text']
    elif provider == 'ollama':
        text = result['message']['content']
    else:
        text = result['choices'][0]['message']['content']
    if not isinstance(text,str):
        raise ValueError('Expected text response')
    return ''.join(c for c in text[:2000] if c.isprintable() or c=='\n')
