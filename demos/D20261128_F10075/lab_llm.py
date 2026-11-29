"""Ask a language model from inside a Paper Lab demo. The demo has no network: each call is a request file that a
trusted helper outside the sandbox answers."""
import json, os, time
_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'llm_io')
def ask(prompt, system='', max_tokens=800, timeout_s=600):
    os.makedirs(_DIR, exist_ok=True)
    rid = '%d_%d' % (os.getpid(), time.time_ns())
    tmp = os.path.join(_DIR, 'req_' + rid + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'prompt': prompt, 'system': system, 'max_tokens': max_tokens}, f)
    os.replace(tmp, os.path.join(_DIR, 'req_' + rid + '.json'))
    resp = os.path.join(_DIR, 'resp_' + rid + '.json')
    end = time.time() + timeout_s
    while time.time() < end:
        if os.path.exists(resp):
            with open(resp, encoding='utf-8') as f:
                r = json.load(f)
            if r.get('ok'):
                return r['text']
            raise RuntimeError('model call failed: ' + str(r.get('error', ''))[:300])
        time.sleep(0.2)
    raise TimeoutError('no answer from the model helper in %d s' % timeout_s)
