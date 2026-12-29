"""Gets the damage for the marks of excellence from Wargaming and writes one small file for each game server.

Runs once a day on GitHub, see .github/workflows/marks.yml. The application ID comes from the secret WG_APPLICATION_ID.
It must stay secret, so this script never prints it.

When one server does not answer, its last published file is kept. When no server answers, the script fails: then
nothing is published, the old files stay, and GitHub writes an email.
"""
import json, os, pathlib, shutil, sys, time, urllib.parse, urllib.request

SERVERS = {'eu': 'api.worldoftanks.eu', 'na': 'api.worldoftanks.com', 'asia': 'api.worldoftanks.asia'}
PERCENT = (20, 40, 55, 65, 75, 85, 95, 100)
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / 'public'


class Wrong(Exception):
    """An error with a text that is safe to print."""


def read(address, form=None):
    """The JSON behind the address. The form is sent in the body, so the ID is never a part of an address."""
    body = None if form is None else urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(address, body, {'User-Agent': 'marks-numbers/1.0'})
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            data = answer.read(5000001)
        if len(data) > 5000000:
            raise Wrong('the answer is too big')
        answer = json.loads(data)
    except (OSError, ValueError) as error:
        raise Wrong('no good answer (%s %s)' % (type(error).__name__, getattr(error, 'code', '')))
    if not isinstance(answer, dict):
        raise Wrong('the answer looks different now')
    return answer


def fromWargaming(host, key):
    answer = read('https://%s/wot/tanks/mastery/' % host,
                  {'application_id': key, 'distribution': 'damage', 'percentile': ','.join(map(str, PERCENT))})
    if answer.get('status') != 'ok':
        error = answer.get('error') or {}          # it also has the ID in 'value', so only these two are printed
        raise Wrong('Wargaming says: %s %s' % (error.get('code'), error.get('message')))
    try:
        damage = {}
        for tank, values in answer['data']['distribution'].items():
            row = [int(values[str(p)]) for p in PERCENT] if values else []
            if row and row[0] > 0 and row == sorted(row) and row[-1] < 30000:
                damage[str(int(tank))] = row
        updated = int(answer['data'].get('updated_at') or time.time())
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise Wrong('the answer looks different now (%s)' % type(error).__name__)
    if len(damage) < 300:
        raise Wrong('only %d good tanks' % len(damage))
    return {'format': 1, 'source': 'Wargaming.net Public API', 'updated': updated, 'percent': PERCENT, 'damage': damage}


def published(name):
    """The file of the last days, from our own page."""
    owner, project = os.environ['GITHUB_REPOSITORY'].split('/')
    old = read('https://%s.github.io/%s/%s.json' % (owner.lower(), project, name))
    if old.get('format') != 1:
        raise Wrong('there is no old file')
    return old


def main():
    key = os.environ.get('WG_APPLICATION_ID', '').strip()
    if not key:
        sys.exit('The secret WG_APPLICATION_ID is missing: Settings, Secrets and variables, Actions.')
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    new = 0
    for name, host in SERVERS.items():
        try:
            table = fromWargaming(host, key)
            new += 1
        except Wrong as problem:
            print('::warning::%s: %s' % (name, problem))
            try:
                table = published(name)
            except Wrong as problem:
                print('::warning::%s: %s' % (name, problem))
                continue
        (OUT / (name + '.json')).write_text(json.dumps(table, separators=(',', ':')), 'ascii')
        print('%s: %d tanks, from %s' % (name, len(table['damage']), time.strftime('%Y-%m-%d', time.gmtime(table['updated']))))
    if not new:
        sys.exit('No server gave new numbers. The old files stay online.')
    shutil.copy(HERE / 'index.html', OUT)


if __name__ == '__main__':
    main()
