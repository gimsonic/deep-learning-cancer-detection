import argparse,json
from pathlib import Path
from backend import V3KerasBackend

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Frozen V3 converted Keras TIFF prediction')
    p.add_argument('image');p.add_argument('--intensity',choices=['auto','windowed8','hu','uint16','unit'],default='auto')
    p.add_argument('--frame',type=int,default=0);p.add_argument('--output');a=p.parse_args()
    result=V3KerasBackend().predict(a.image,a.intensity,a.frame);text=json.dumps(result,indent=2);print(text)
    if a.output:
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8')
