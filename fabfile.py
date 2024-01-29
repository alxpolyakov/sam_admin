from sam_masters.deploy_settings import HOST, DST_DIR, NPM_DIR, PORT, USER
from fabric.connection import Connection
from fabric import task


@task
def deploy(c):
    """Deploys project"""
    conn = Connection(HOST, USER, PORT)
    conn.run('cd %s; git pull origin master' % (DST_DIR,))
    print('cd %s; '
             'source .env/bin/activate; pip install -r %s/requierements.txt' % (DST_DIR, DST_DIR,))
    conn.run('cd %s; '
             'source .env/bin/activate; pip install -r %s/requierements.txt' % (DST_DIR, DST_DIR,))
    conn.run('cd %s; npm install; npm run build' % (NPM_DIR,))
    # local_settings = os.path.join(BASE_DIR, 'conf', 'remote_local_settings.py')
    # conn.put(local_settings, remote='%s/common/local_settings.py' % (current,))
    conn.run('cd %s; source .env/bin/activate; ./manage.py migrate; ./manage.py collectstatic --no-input' % (DST_DIR,))
    conn.run('/usr/bin/supervisorctl restart gunicorn')













