"""Warm fork server: keeps cadquery/OCP/VTK imported (≈3-5 s per cold python start) and forks one child per request.

    python -m cqw.server [--sock PATH]          (bin/cqw starts it on demand)
Request: one JSON line {"argv": [...], "cwd": "...", "env": {...}}. The child chdirs, writes stdout/stderr to the socket,
then a trailer b"\\0EXIT <code>\\n". The server re-execs itself when any cqw/*.py changes, so edits are picked up.
The socket and its directory are user-private (0600/0700): anyone who can connect can run `cqw run <script>` as you.
A lock file next to the socket keeps a second server for the same socket from starting.
"""
import fcntl, glob, json, os, signal, socket, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
def default_sock():
    return os.environ.get('CQW_SOCK') or os.path.join(os.path.expanduser('~/.cache/cqw'), 'cqw-' + __import__('hashlib').md5(ROOT.encode()).hexdigest()[:8] + '.sock')
def src_mtime(): return max(os.path.getmtime(p) for p in glob.glob(os.path.join(HERE, '*.py')))

def child(conn, req):
    code = 0
    try:
        fd = conn.fileno(); os.dup2(fd, 1); os.dup2(fd, 2)
        sys.stdout = os.fdopen(1, 'w', buffering=1); sys.stderr = os.fdopen(2, 'w', buffering=1)
        os.chdir(req.get('cwd') or '.'); os.environ.update(req.get('env') or {})
        sys.argv = ['cqw'] + req['argv']
        from cqw.cli import main
        code = main(req['argv']) or 0
    except SystemExit as e:
        if isinstance(e.code, int): code = e.code
        elif e.code is None: code = 0
        else: print(e.code, file=sys.stderr); code = 1
    except BaseException: traceback.print_exc(); code = 1
    try: sys.stdout.flush(); sys.stderr.flush(); os.write(1, f'\0EXIT {code}\n'.encode())
    finally: os._exit(0)

def serve(sock_path):
    os.environ.setdefault('OBJC_DISABLE_INITIALIZE_FORK_SAFETY', 'YES')
    sys.path.insert(0, ROOT)
    d = os.path.dirname(sock_path); os.makedirs(d, mode=0o700, exist_ok=True); os.chmod(d, 0o700)
    lock = open(sock_path + '.lock', 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: print(f'cqw server already running for {sock_path}', flush=True); return
    import cadquery, numpy, cqw.build, cqw.checks, cqw.render, cqw.asm, cqw.cache, cqw.cli  # noqa: F401  (warm imports)
    try: import vtk  # noqa: F401
    except Exception: pass
    t0 = src_mtime()
    if os.path.exists(sock_path): os.unlink(sock_path)
    old = os.umask(0o077)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); srv.bind(sock_path); srv.listen(16)
    os.umask(old); os.chmod(sock_path, 0o600)
    def reap(*_):
        try:
            while os.waitpid(-1, os.WNOHANG)[0]: pass
        except ChildProcessError: pass
    signal.signal(signal.SIGCHLD, reap)
    print(f'cqw server ready {sock_path} pid {os.getpid()}', flush=True)
    while True:
        try: conn, _ = srv.accept()
        except InterruptedError: continue
        if src_mtime() > t0:                                 # code changed: tell the client to retry, then restart
            conn.sendall(b'\0RESTART\n'); conn.close(); srv.close(); os.unlink(sock_path)
            fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
            os.execv(sys.executable, [sys.executable, '-m', 'cqw.server', '--sock', sock_path])
        buf = b''
        while not buf.endswith(b'\n'):
            x = conn.recv(65536)
            if not x: break
            buf += x
        try: req = json.loads(buf)
        except Exception: conn.close(); continue
        if req.get('argv') == ['__stop__']: conn.sendall(b'\0EXIT 0\n'); conn.close(); os.unlink(sock_path); return
        if os.fork() == 0: srv.close(); child(conn, req)
        conn.close()

if __name__ == '__main__':
    p = default_sock()
    if '--sock' in sys.argv: p = sys.argv[sys.argv.index('--sock') + 1]
    serve(p)
