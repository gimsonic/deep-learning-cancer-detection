"""Verify the deployed shared API using six included TIFF references (stdlib only)."""
import argparse,json,math,urllib.request,urllib.error,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--url',default='http://127.0.0.1:8000');args=ap.parse_args()
for sample in json.loads((ROOT/'runtime/samples/manifest.json').read_text()):
    path=ROOT/'runtime'/sample['file'];expected=sample['expected'];boundary=uuid.uuid4().hex
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="cancer_type"\r\n\r\nlung\r\n'
          f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
          'Content-Type: image/tiff\r\n\r\n').encode()+path.read_bytes()+f'\r\n--{boundary}--\r\n'.encode()
    request=urllib.request.Request(args.url.rstrip('/')+'/predict',data=body,
        headers={'Content-Type':'multipart/form-data; boundary='+boundary},method='POST')
    try:
        with urllib.request.urlopen(request,timeout=240) as response:actual=json.load(response)
    except urllib.error.HTTPError as exc:raise SystemExit(f'API returned HTTP {exc.code}: {exc.read().decode()}')
    normal=expected['verdict']=='NORMAL'
    assert actual['stage1_label']==expected['stage1'].lower(),actual
    assert actual['stage2_label']==(None if normal else expected['verdict'].lower()),actual
    s1=expected['normal_score'] if normal else expected['abnormal_score']
    s2=None if normal else expected['malignant_score'] if expected['verdict']=='MALIGNANT' else expected['benign_score']
    assert math.isclose(actual['stage1_confidence'],s1,rel_tol=0,abs_tol=1e-6),actual
    assert actual['stage2_confidence'] is None if s2 is None else math.isclose(actual['stage2_confidence'],s2,rel_tol=0,abs_tol=1e-6)
    assert actual['is_mock'] is False and actual['annotated_image'],actual
    print(path.name,expected['verdict'],'PASS',flush=True)
print('All six hosted API checks passed.')
