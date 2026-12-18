"""Check the local download and login flow without printing credentials."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import ssl

import httpx


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('.runtime/lab.json'))
    parser.add_argument('--port', type=int, default=8443)
    parser.add_argument('--check-installer', action='store_true')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    context = ssl.create_default_context(cafile=args.config.parent / 'tls' / 'ca.crt')
    with httpx.Client(base_url=f'https://localhost:{args.port}', verify=context, trust_env=False, timeout=20) as client:
        health = client.get('/health')
        health.raise_for_status()
        assert health.json()['product'] == 'KidSafe'
        landing = client.get('/', follow_redirects=True)
        landing.raise_for_status()
        assert landing.url.path == '/download' and 'class="nav-dashboard" href="/login"' in landing.text
        page = client.get('/login')
        page.raise_for_status()
        # /login sets a pre-auth CSRF cookie, so signing in needs the matching token.
        csrf = re.search(r'name="login-csrf" content="([^"]+)"', page.text).group(1)
        assert client.get('/app/overview').headers.get('location') == '/login'
        login = client.post('/api/auth/login', json={'username': config['demo_username'], 'password': config['demo_password']},
                            headers={'X-CSRF-Token': csrf})
        login.raise_for_status()
        client.headers['X-CSRF-Token'] = login.json()['csrf_token']
        overview = client.get('/app/overview')
        overview.raise_for_status()
        assert 'id="sidebar-pages"' in overview.text
        client.get('/api/children').raise_for_status()
        client.post('/api/auth/logout').raise_for_status()
        if args.check_installer:
            expected = (Path(__file__).resolve().parents[1] / 'releases/KidSafe-Setup-x64.exe.sha256').read_text().split()[0]
            digest = sha256()
            with client.stream('GET', '/download/windows') as setup:
                setup.raise_for_status()
                assert 'KidSafe-Setup-x64.exe' in setup.headers.get('content-disposition', '')
                for chunk in setup.iter_bytes():
                    digest.update(chunk)
            assert digest.hexdigest() == expected.lower(), 'Downloaded installer SHA-256 mismatch'
            print('PASS: Windows installer download matches its SHA-256')
    print('PASS: trusted TLS, download page first, protected overview, parent login and logout')


if __name__ == '__main__':
    main()
