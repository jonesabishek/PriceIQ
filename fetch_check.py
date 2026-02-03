import requests
for path in ['/', '/raw_dashboard']:
    try:
        r = requests.get(f'http://127.0.0.1:5000{path}')
        print(path, r.status_code, len(r.content))
        print(r.text[:800])
        print('-'*80)
    except Exception as e:
        print(path, 'ERROR', e)
