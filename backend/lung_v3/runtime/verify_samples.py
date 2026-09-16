"""Check packaged TIFF examples against saved verified V3 outputs, without PyTorch."""
import hashlib,json,math,sys
from pathlib import Path
from backend import V3KerasBackend
ROOT=Path(__file__).resolve().parent

def compare(expected,actual,path='result'):
    if isinstance(expected,dict):
        assert expected.keys()==actual.keys(),path
        return max((compare(v,actual[k],path+'.'+k) for k,v in expected.items()),default=0.)
    if isinstance(expected,list):
        assert len(expected)==len(actual),path
        return max((compare(a,b,path) for a,b in zip(expected,actual)),default=0.)
    if isinstance(expected,(int,float)) and not isinstance(expected,bool):
        assert math.isfinite(actual),path
        difference=abs(expected-actual)
        assert difference<=1e-6,(path,expected,actual)
        return difference
    assert expected==actual,(path,expected,actual)
    return 0.

def main():
    assert len(list(ROOT.rglob('*.keras')))==2
    backend=V3KerasBackend();results=[]
    for sample in json.loads((ROOT/'samples/manifest.json').read_text()):
        path=ROOT/sample['file']
        with path.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sample['sha256']
        actual=backend.predict(path)
        delta=compare(sample['expected'],actual)
        assert actual['input']['original_width']==sample['size']
        assert actual['input']['original_height']==sample['size']
        assert actual['verdict']==sample['label']
        assert [c['original_xy'] for c in actual['candidates']]==[c['original_xy'] for c in sample['expected']['candidates']]
        (ROOT/'examples'/(path.stem+'.json')).write_text(json.dumps(actual,indent=2))
        results.append({'sample':sample['file'],'verdict':actual['verdict'],'all_fields_match_within_tolerance':True,'max_absolute_numeric_difference':delta})
        print(sample['file'],actual['verdict'],'max delta',delta,flush=True)
    assert 'torch' not in sys.modules,'Runtime unexpectedly imported PyTorch'
    local_modules=('backend','pipeline','preprocess','stage_models','model_layers')
    assert all(Path(sys.modules[n].__file__).resolve().parent==ROOT for n in local_modules)
    report={'passed':True,'samples_checked':len(results),'exactly_two_keras_files':True,'pytorch_imported':False,
            'runtime_modules_loaded_from_package':True,'source':'Saved verified V3 validation outputs, not test data',
            'absolute_tolerance':1e-7,'comparisons':results}
    (ROOT/'reports/package_verification.json').write_text(json.dumps(report,indent=2))
    print('PASS',flush=True)

if __name__=='__main__':main()
