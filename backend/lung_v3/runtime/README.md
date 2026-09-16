# Final V3 two-model Keras backend package

Exactly two Keras files contain all six previously converted V3 networks. No
retraining, PyTorch conversion, weight approximation or pruning was performed.
The package needs no original project, PyTorch files, training code or dataset.

## Install and run

Use Python 3.13 (the verified runtime was Python 3.13.7) and a separate environment.
From this package folder on Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B predict.py samples\malignant_512.tif --output prediction.json
.\.venv\Scripts\python.exe -B verify_samples.py
```

On the current computer, the already installed runtime can be used without setup:

```powershell
& 'F:\Lung_Cancer\Final_model\V3_KERAS_CONVERSION\.venv\Scripts\python.exe' -B 'F:\Lung_Cancer\Final_model\FINAL_TWO_MODEL_KERAS_PACKAGE\predict.py' 'F:\Lung_Cancer\Final_model\FINAL_TWO_MODEL_KERAS_PACKAGE\samples\malignant_512.tif'
```

That existing environment is a convenience, not a package dependency. A new
environment installed from requirements.txt supports the same package. Native
Windows TensorFlow uses CPU. Reverify on other devices or library versions.

## Backend integration

Put this folder on the Python import path, then load once per worker:

```python
from backend import V3KerasBackend
model = V3KerasBackend()
result = model.predict('/path/to/scan.tif', intensity='auto', frame=0)
# result['verdict']: NORMAL, BENIGN or MALIGNANT
# result['stage1']: NORMAL or ABNORMAL
```

The backend serializes calls with a lock. Invalid image/intensity inputs raise
ValueError; map these to an appropriate client error in your API. Multipage TIFFs
use the explicit frame argument. This is a slice prediction, not volume aggregation.

## Model contract

| File | Embedded networks and operations | Tensor input/output |
|---|---|---|
| normal_vs_abnormal.keras | detector_seed123, detector_seed42, balanced_detector_2026; sigmoid, horizontal flip averaging, proposal ensemble | float32 [N,1,384,384] -> dictionary of four probability maps [N,1,96,96] |
| malignant_vs_benign.keras | classifier_seed123, classifier_seed42, center_123; sigmoid, original/flip averaging, 75% base + 25% center blend | float32 [N,1,96,96] patches and [N,3,128,128] views -> float64 [N] raw malignant scores |

These are complete serialized ensemble models, not renamed files. Import
stage_models before direct keras.models.load_model(..., compile=False), so its
custom classes and model_layers classes are registered. No extra .keras files
are loaded by either model. Use backend.predict for the complete TIFF pathway;
the models' outputs require the pipeline's preserved candidate and decision logic.

## One preprocessing file

preprocess.py is the **only preprocessing code file**. It contains the unchanged
V3 TIFF normalization, canvas resize/padding, detector input, crop extraction and
coordinate mapping, plus the exact candidate_input function moved from the old
pipeline. There is no second implementation. Both stages use this file.
model_layers.py contains serialized neural-network operators, including original
frozen input normalization buffers and centered-network resize; these are part
of the trained architecture, not a second TIFF preprocessing implementation.

8-bit grayscale TIFFs must represent axial CT exports windowed to [-1000,400] HU.
Other supported encodings require --intensity hu, unit, uint16 or windowed8.
Inputs support 32–8192 pixels per dimension, including 224 and 512. Shapes are
adapted by the single preprocessing path; model tensors have fixed spatial sizes.
Arbitrary windowing, color images and ambiguous intensity encodings are not
interchangeable with the verified CT inputs.

## Frozen decisions and configuration

configs/selection.json is the unchanged final V3 configuration: Stage 1 raw
abnormal threshold 0.30554403364658356, Stage 2 raw malignant threshold
0.35244508972391486, calibration coefficients and class mappings (0 benign,
1 malignant). Do not substitute 0.5 for these thresholds. The stage 2 blend is
also embedded in malignant_vs_benign.keras and must remain 0.25 for the center
network. No threshold tuning is part of this package.

The proposal map uses local maxima with a 7-pixel filter, minimum score 0.01 and
up to 20 candidates. The balanced map supplies the 3x3 local abnormal score.
The pipeline keeps up to three candidates above the abnormal threshold. None
means NORMAL; otherwise any malignant score above its raw threshold means
MALIGNANT, with BENIGN as the remaining outcome. Calibration and output metadata
are preserved in pipeline.py. configs/pipeline.json is the original base V3
provenance snapshot; its old thresholds and .pt names are not runtime model paths
or the final V3 thresholds. No .pt file is required.

## Examples, verification and limitations

samples contains one normal, benign and malignant validation example at each
size. manifest.json records provenance, hashes and expected verified V3 results.
examples contains actual package JSON outputs. verify_samples.py loads only the
two packaged models and compares all output fields with these saved references.
reports/assembly.json records embedded-weight and serialization checks;
reports/package_verification.json records the completed sample checks.

reports/source_v3_equivalence.json documents the prior six-network audit of 722
images at both sizes: all 1,444 decisions and candidate locations matched original
PyTorch, with small numerical differences. This is provenance, not a claim that
the new two-file container was separately audited on all 722 images. The package's
own verified scope is stated in reports/package_verification.json.

V3 has existing errors and resize sensitivity: in the full source audit, 101
images changed prediction between 224 and 512 in both frameworks. Validation
accuracy was 82.51% at 224 and 81.56% at 512; malignant recall was 87.72% and
96.49%, respectively. Packaging does not fix these errors or establish clinical
patient-level cancer diagnosis. Keep raw scores, calibrated scores and verdicts
distinct when integrating the API.
