import importlib, traceback, inspect, sys

try:
    m = importlib.import_module('pricing_engine')
    print('Loaded:', m.__file__)
    print('Has pricing_logic:', hasattr(m, 'pricing_logic'))
    print('Dir with types:')
    for name in [n for n in dir(m) if not n.startswith('__')]:
        obj = getattr(m, name)
        print(' -', name, type(obj))

    print('\nModule source preview:')
    with open(m.__file__, 'r', encoding='utf-8') as f:
        src = f.read()
    print(src)
except Exception:
    traceback.print_exc()
