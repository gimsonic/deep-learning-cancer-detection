"""Private stdin/stdout worker. Not an additional public HTTP backend."""
import base64,io,json,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
protocol=sys.stdout;sys.stdout=sys.stderr
sys.path.insert(0,str(ROOT/'runtime'))
model=None

def analyze(path):
    global model
    from PIL import Image,ImageDraw
    import numpy as np
    # Validate the actual encoding, not the browser's MIME label.
    with Image.open(path) as image:
        if image.format!='TIFF':raise ValueError('Lung V3 requires an original CT TIFF image, not an X-ray, JPEG, PNG or screenshot.')
    if model is None:
        try:
            from backend import V3KerasBackend
            model=V3KerasBackend()
        except Exception as exc:
            raise RuntimeError('Lung model initialization failed') from exc
    with model.lock:result,trace=model.pipeline.analyze(path,trace=True)
    preview=Image.fromarray(np.round(trace['canvas']*255).astype('uint8')).convert('RGB')
    draw=ImageDraw.Draw(preview)
    for candidate in result['candidates']:
        x,y=candidate['x'],candidate['y'];draw.ellipse((x-12,y-12,x+12,y+12),outline='#ffdb67',width=2)
    buf=io.BytesIO();preview.save(buf,format='JPEG',quality=95)
    normal=result['verdict']=='NORMAL';malignant=result['verdict']=='MALIGNANT'
    return {'cancer_type':'lung','stage1_label':result['stage1'].lower(),
            'stage1_confidence':result['normal_score'] if normal else result['abnormal_score'],
            'stage2_label':None if normal else result['verdict'].lower(),
            'stage2_confidence':None if normal else result['malignant_score'] if malignant else result['benign_score'],
            'is_mock':False,'message':'No suspicious abnormality detected.' if normal else 'Suspicious abnormality detected.',
            'annotated_image':base64.b64encode(buf.getvalue()).decode()}

for line in sys.stdin:
    try:
        request=json.loads(line);response={'result':analyze(request['path'])}
    except (ValueError,OSError,IndexError) as exc:response={'kind':'input','error':str(exc)}
    except Exception:
        traceback.print_exc();response={'kind':'runtime','error':'Lung V3 could not run. Check the isolated runtime installation and worker.log. No prediction was produced.'}
    protocol.write(json.dumps(response)+'\n');protocol.flush()
