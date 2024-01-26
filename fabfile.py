from sam_masters.deploy_settings import HOST, DST_DIR, NPM_DIR, REPO
from fabric.connection import Connection
from subprocess import Popen, PIPE
from fabric import task
# from colorama import Fore, Style
import os
from sam_masters.settings import BASE_DIR

versions_dir = '%s/%s' % (DST_DIR, 'versions')


@task
def deploy(c):
    """Deploys project"""
    conn = Connection(HOST)
    conn.run('cd %s; '
             'source .env/bin/activate; pip install -r requirements.txt' % (DST_DIR, ))
    conn.run('cd %s; npm install; npm run build' % (NPM_DIR,))
    # local_settings = os.path.join(BASE_DIR, 'conf', 'remote_local_settings.py')
    # conn.put(local_settings, remote='%s/common/local_settings.py' % (current,))
    conn.run('cd %s; source .env/bin/activate; ./manage.py migrate; ./manage.py collectstatic --no-input' % (DST_DIR,))
    conn.run('/usr/bin/supervisorctl restart gunicorn')













