"""Deploy the consent bundle and native form frames to the Summit preview only."""
import base64, hashlib, io, os, posixpath, re, socket, sys, uuid
from pathlib import Path
import paramiko

HOST = 'summitatanthem.sftp.wpengine.com'
ROOT = Path(__file__).resolve().parent
ASSETS = 'preview/assets/'
def patch_page(path, data):
    page = data.decode()
    if 'summit-consent.js' in page:
        return data
    php = path == 'front-page.php'
    es = '/es/' in path
    asset = ('/wp-content/themes/summit-at-anthem/preview/assets/' if php else
             posixpath.relpath(ASSETS, posixpath.dirname(path)) + '/')
    tags = f'<link rel="stylesheet" href="{asset}summit-consent.css"><script defer src="{asset}summit-consent.js"></script>'
    if 'data-kind="leasing"' in page or 'data-kind="maintenance"' in page:
        leasing = 'data-kind="leasing"' in page
        number = (5 if es else 3) if leasing else (6 if es else 4)
        title = ('Solicitar una visita' if leasing else 'Servicios para inquilinos') if es else ('Schedule a tour' if leasing else 'Tenant services')
        frame = f'<p class="tour-suite-context" hidden></p><iframe data-summit-form title="{title}" src="/?summit_preview_form={number}" style="width:100%;height:560px;border:0;display:block"></iframe>'
        page, count = re.subn(r'<form\b[^>]*data-kind="(?:leasing|maintenance)"[^>]*>.*?</form>', lambda _: frame, page, flags=re.S)
        if count != 1: raise ValueError(f'Unexpected form count: {path}')
        page = page.replace("frame-src 'none'", "frame-src 'self'").replace("frame-src &#x27;none&#x27;", "frame-src &#x27;self&#x27;")
        tags += f'<script defer src="{asset}summit-frame.js"></script>'
    if path.endswith('/legal.html'):
        en = [
            ('This preview’s maintenance form creates a local test receipt only.', 'Test requests are saved in WordPress. They are not sent to the property manager.'),
            ('The tour form asks', 'Please use fictional contact details. WordPress stores test entries on WP Engine. Entries are not routed to leasing, management or marketing services.'),
            ('This tab uses session storage', 'Your cookie choices are stored locally. You can revise them under Cookie settings. Session storage also remembers suite navigation.'),
            ('This control clears', 'The control above clears browser navigation data only. It does not erase entries stored in WordPress.'),
            ('The hosting service uses', 'WP Engine hosts this preview and may process technical requests and security logs.'),
        ]
        spanish = [
            ('Este formulario solo genera un comprobante local de prueba.', 'WordPress guarda las solicitudes de prueba. El administrador del edificio no las recibe.'),
            ('El formulario de visitas solicita', 'Use datos de contacto ficticios. WordPress guarda las pruebas en WP Engine. No se envían al equipo de arrendamiento, al administrador ni a servicios de marketing.'),
            ('Esta pestaña usa almacenamiento', 'Las preferencias de cookies se guardan en este dispositivo. Puede cambiarlas en Preferencias de cookies. La sesión también recuerda la navegación por las oficinas.'),
            ('El control borra', 'El control anterior borra los datos de navegación del navegador. No elimina los envíos guardados en WordPress.'),
            ('El servicio de alojamiento utiliza', 'WP Engine aloja esta vista previa y puede procesar solicitudes técnicas y registros de seguridad.'),
        ]
        for prefix, new in (spanish if es else en):
            if prefix.startswith(('This preview', 'Este formulario')):
                page = page.replace(prefix, new)
            else:
                page = re.sub(r'<p>' + re.escape(prefix) + r'.*?</p>', lambda _: '<p>'+new+'</p>', page, count=1, flags=re.S)
        page = page.replace(' For OpenAI account or hosting requests, use its privacy portal.', '').replace(' Para datos de cuenta o alojamiento de OpenAI, utilice su portal de privacidad.', '')
        page = re.sub(r'<a href="https://openai.com/policies/privacy-policy/">.*?</a> · <a href="https://openai.com/policies/cookie-policy/">.*?</a> · <a href="https://privacy.openai.com/">.*?</a>', '<a href="https://wpengine.com/legal/privacy/">WP Engine</a>', page)
    if '</head>' not in page: raise ValueError(path)
    return page.replace('</head>', tags + '</head>', 1).encode()

def deploy():
    hostkey = os.environ['SUMMIT_SFTP_HOST_SHA256'].strip()
    if not re.fullmatch(r'SHA256:[A-Za-z0-9+/]{43}', hostkey): raise ValueError('Expected SHA256 host fingerprint')
    with socket.create_connection((HOST, 2222), timeout=25) as sock, paramiko.Transport(sock) as transport:
        transport.start_client(timeout=20)
        fingerprint = base64.b64encode(hashlib.sha256(transport.get_remote_server_key().asbytes()).digest()).decode().rstrip('=')
        if 'SHA256:' + fingerprint != hostkey: raise ValueError('WP Engine host fingerprint mismatch')
        transport.auth_password(os.environ['SUMMIT_SFTP_USER'], os.environ['SUMMIT_SFTP_PASSWORD'])
        with paramiko.SFTPClient.from_transport(transport) as sftp:
            listing = sftp.listdir('.')
            if not {'style.css','front-page.php','preview'} <= set(listing): raise ValueError('SFTP login must open in the Summit theme directory')
            def read(name):
                with sftp.open(name,'rb') as f: return f.read()
            front = read('front-page.php')
            if b'Summit at Anthem' not in front: raise ValueError('Unexpected theme')
            changes = {}
            for src, dest in [('build/consent.js','summit-consent.js'),('build/consent.css','summit-consent.css'),('deploy/summit-frame.js','summit-frame.js'),('deploy/summit-frame.css','summit-frame.css')]:
                changes[ASSETS + dest] = (ROOT.parent/src).read_bytes()
            changes['summit-form-frame.php'] = (ROOT/'form-frame.php').read_bytes()
            functions = read('functions.php') if 'functions.php' in listing else b'<?php\n'
            if b'summit-form-frame.php' not in functions:
                functions = functions.rstrip()
                if functions.endswith(b'?>'): functions = functions[:-2]
                changes['functions.php'] = functions + b"\nrequire_once __DIR__ . '/summit-form-frame.php';\n"
            # Deploy only generated release assets. Keep unrelated theme files intact.
            dist = ROOT.parents[2] / 'site' / 'dist'
            for source in sorted(dist.rglob('*.html')):
                path = 'preview/' + source.relative_to(dist).as_posix()
                changes[path] = patch_page(path, source.read_bytes())
            for pattern in ('assets/site.js','assets/plans/*.pdf','assets/plans/suite-*.svg','assets/plans/floor-2.svg'):
                for source in sorted(dist.glob(pattern)):
                    changes['preview/' + source.relative_to(dist).as_posix()] = source.read_bytes()
            # Use the same rendered home on both URLs. Keep WordPress lifecycle hooks.
            home = changes['preview/index.html'].decode()
            def home_url(match):
                attr, value = match.groups()
                if value.startswith(('assets/','es/','suites/')) or re.match(r'^[a-z-]+\.html', value):
                    value = '/wp-content/themes/summit-at-anthem/preview/' + value
                return attr + '="' + value + '"'
            home = re.sub(r'\b(href|src|srcset|data-phone|data-desktop)="([^"]*)"', home_url, home)
            # Consent and frame tags for preview/index.html use assets/... as well.
            home = home.replace('</head>', '<?php wp_head(); ?></head>').replace('<body>', '<body><?php wp_body_open(); ?>').replace('</body>', '<?php wp_footer(); ?></body>')
            changes['front-page.php'] = ("<?php defined('ABSPATH') || exit; ?>\n" + home).encode()
            token = uuid.uuid4().hex
            previous, completed = {}, []
            def put(name, data):
                # Keep temporary PHP files executable as PHP until the atomic rename.
                temporary = posixpath.join(posixpath.dirname(name), '.summit-'+token+'-'+posixpath.basename(name))
                try:
                    sftp.putfo(io.BytesIO(data),temporary,confirm=True)
                    if read(temporary) != data: raise IOError('Upload verification failed')
                    sftp.posix_rename(temporary,name)
                finally:
                    try: sftp.remove(temporary)
                    except FileNotFoundError: pass
            try:
                for name, body in changes.items():
                    try: old=read(name)
                    except FileNotFoundError: old=None
                    if body == old: continue
                    previous[name]=old
                    put(name,body)
                    completed.append(name)
                print('Verified deployed files:',len(completed))
            except Exception:
                for name in reversed(completed):
                    if previous[name] is None: sftp.remove(name)
                    else: put(name,previous[name])
                raise
if __name__=='__main__': deploy()
