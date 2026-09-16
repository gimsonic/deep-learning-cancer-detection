"""TensorFlow execution with frozen V3 NumPy/SciPy/OpenCV decision logic."""
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter
from scipy.special import expit
from model_layers import keras,tf
import stage_models
from preprocess import read_tiff,extract_patch,original_point,detector_input,candidate_input
ROOT=Path(__file__).resolve().parent

def candidates(heatmap,threshold=0.,limit=5):
    maxima=(heatmap==maximum_filter(heatmap,size=7,mode='constant'))&(heatmap>=threshold)
    yy,xx=np.where(maxima);order=np.argsort(heatmap[yy,xx])[::-1][:limit]
    return [{'x':float(xx[i]*512/heatmap.shape[1]),'y':float(yy[i]*512/heatmap.shape[0]),'score':float(heatmap[yy[i],xx[i]])} for i in order]

def calibrated(prob,parameters):
    logit=np.log(np.clip(prob,1e-6,1-1e-6)/(1-np.clip(prob,1e-6,1-1e-6)))
    return float(expit(parameters['slope']*logit+parameters['intercept']))


class KerasV3:
    def __init__(self):
        self.config=json.loads((ROOT/'configs/selection.json').read_text())
        self.base=json.loads((ROOT/'configs/pipeline.json').read_text())
        integrity=json.loads((ROOT/'reports/assembly.json').read_text())
        for name,expected in integrity['package_model_sha256'].items():
            with (ROOT/name).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise ValueError('Model integrity check failed: '+name)
        self.stage1=keras.models.load_model(ROOT/'normal_vs_abnormal.keras',compile=False)
        self.stage2=keras.models.load_model(ROOT/'malignant_vs_benign.keras',compile=False)

    def detector_maps(self,canvas):
        maps=self.stage1(tf.convert_to_tensor(detector_input(canvas)[None,None],tf.float32),training=False)
        return {name:t.numpy()[0,0] for name,t in maps.items()}

    def patch_scores(self,canvas,items):
        patches=np.stack([extract_patch(canvas,r['x'],r['y']) for r in items])[:,None]
        views=np.stack([candidate_input(canvas,r['x'],r['y']) for r in items])
        return self.stage2([tf.convert_to_tensor(patches,tf.float32),tf.convert_to_tensor(views,tf.float32)],training=False).numpy()

    def analyze(self,path,intensity='auto',frame=0,trace=False):
        canvas,meta=read_tiff(path,intensity,frame);maps=self.detector_maps(canvas)
        items=candidates(maps['proposal_ensemble'],.01,20)
        if items:
            mal=self.patch_scores(canvas,items);h=maps['balanced_detector_2026']
            for i,r in enumerate(items):
                x=int(np.clip(round(r['x']/512*h.shape[1]),0,h.shape[1]-1));y=int(np.clip(round(r['y']/512*h.shape[0]),0,h.shape[0]-1))
                det=float(h[max(0,y-1):y+2,max(0,x-1):x+2].max())
                r.update(abnormal_raw=det,malignant_raw=float(mal[i]),malignant_score=calibrated(mal[i],self.config['classifier_calibration']),original_xy=original_point(r['x'],r['y'],meta))
        raw=max((r['abnormal_raw'] for r in items),default=0.)
        active=sorted([r for r in items if r['abnormal_raw']>=self.config['abnormal_threshold']],key=lambda r:r['abnormal_raw'],reverse=True)[:3]
        malignant=max((r['malignant_score'] for r in active),default=None)
        verdict='NORMAL' if not active else 'MALIGNANT' if max(r['malignant_raw'] for r in active)>=self.config['malignant_threshold'] else 'BENIGN'
        abn=calibrated(raw,self.config['detector_calibration'])
        result={'verdict':verdict,'stage1':'ABNORMAL' if active else 'NORMAL','abnormal_score':abn,'normal_score':1-abn,
                'malignant_score':malignant,'benign_score':None if malignant is None else 1-malignant,
                'candidates':active,'input':meta,'model_version':'ct-tiff-v3-keras-conversion','review_required':True,
                'meaning':{'NORMAL':'No finding crossed the threshold on this slice; patient cancer is not ruled out.',
                           'BENIGN':'The finding resembles benign-rated nodules.',
                           'MALIGNANT':'The finding resembles malignant-rated nodules; this is not a confirmed diagnosis.'}[verdict],
                'scope':'Converted V3 research pipeline; see equivalence report before deployment.',
                'decision_thresholds':{'abnormal_score':calibrated(self.config['abnormal_threshold'],self.config['detector_calibration']),
                                       'malignant_score':calibrated(self.config['malignant_threshold'],self.config['classifier_calibration'])},
                'score_note':'Validation-calibrated screening scores, not clinical cancer probabilities.'}
        return (result,{'maps':maps,'all_candidates':items,'canvas':canvas}) if trace else result
