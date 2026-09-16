"""Lung-only bridge to an isolated, persistent V3 model process."""
import atexit,json,os,queue,subprocess,tempfile,threading
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]/'lung_v3'
_lock=threading.Lock();_process=None;_messages=None;_log=None

class LungUnavailable(RuntimeError):pass

def close():
    global _process,_log
    if _process is not None:
        if _process.poll() is None:
            _process.terminate()
            try:_process.wait(timeout=5)
            except subprocess.TimeoutExpired:_process.kill();_process.wait()
        _process=None
    if _log is not None:_log.close();_log=None

def _start():
    global _process,_messages,_log
    if _process is not None and _process.poll() is None:return
    close()
    default=ROOT/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    python=Path(os.environ.get('LUNG_V3_PYTHON',str(default)))
    if not python.is_file():raise LungUnavailable('Lung V3 runtime is not installed. Run backend/lung_v3/setup_windows.cmd or see its README.')
    logs=ROOT/'logs';logs.mkdir(exist_ok=True)
    _log=(logs/'worker.log').open('a',encoding='utf-8')
    env=os.environ.copy();env.pop('PYTHONPATH',None);env['PYTHONNOUSERSITE']='1'
    _process=subprocess.Popen([str(python),'-B',str(ROOT/'worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
        stderr=_log,text=True,encoding='utf-8',bufsize=1,cwd=str(ROOT),env=env,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    _messages=queue.Queue()
    proc,messages=_process,_messages
    def read():
        for line in proc.stdout:messages.put(line)
        messages.put(None)
    threading.Thread(target=read,daemon=True).start()

def predict(file_bytes):
    if not file_bytes or len(file_bytes)>32*1024*1024:raise ValueError('Lung TIFF must be between 1 byte and 32 MB.')
    with _lock:
        _start()
        with tempfile.TemporaryDirectory(prefix='lung-v3-') as scratch:
            image=Path(scratch)/'upload.tif';image.write_bytes(file_bytes)
            try:
                _process.stdin.write(json.dumps({'path':str(image)})+'\n');_process.stdin.flush()
                line=_messages.get(timeout=180)
                if line is None:raise LungUnavailable('Lung model process stopped. See backend/lung_v3/logs/worker.log.')
                response=json.loads(line)
            except (queue.Empty,BrokenPipeError,OSError,json.JSONDecodeError) as exc:
                close();raise LungUnavailable('Lung analysis was unavailable or timed out. No prediction was produced.') from exc
            if response.get('error'):
                if response.get('kind')=='input':raise ValueError(response['error'])
                raise LungUnavailable(response['error'])
            return response['result']

atexit.register(close)
