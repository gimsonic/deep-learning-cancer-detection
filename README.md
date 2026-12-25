<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset=".github/curiesense-header.png">
    <img src=".github/curiesense-header-dark.png" alt="CurieSense AI — Cancer Detection System" width="100%">
  </picture>
</p>

<p align="center">
  Deep learning for breast, lung, skin and oral cancer image analysis
</p>

<p align="center">
  <a href="https://www.curiesense.tech/">Project website</a> &nbsp;·&nbsp;
  <a href="#imaging-pipelines">Pipelines</a> &nbsp;·&nbsp;
  <a href="#lung-model-evaluation">Evaluation</a> &nbsp;·&nbsp;
  <a href="#team">Team</a> &nbsp;·&nbsp;
  <a href="#run-locally">Setup</a>
</p>

We built CurieSense AI as a second-year group project at the **University of Kelaniya**. Our team developed models for different types of medical images, each with its own preprocessing steps and input requirements.

The [Next.js interface](frontend/app/detect/page.tsx) sends each image to a [FastAPI endpoint](backend/app/routers/predict.py) that selects the appropriate pipeline. The interface displays each stage’s prediction alongside a heatmap for mammograms or candidate markers for lung CT slices.

*CurieSense AI is a research prototype. It has not been validated for clinical diagnosis.*

<details>
<summary>View the analysis interface</summary>

![CurieSense analysis workspace showing the four imaging options and upload controls](.github/analysis.png)

</details>

## Imaging pipelines

| Workflow | Input | What the application does |
| --- | --- | --- |
| Breast | Mammogram | Scores overlapping tissue patches with two ResNet50 models and maps the first-stage scores back onto the image. |
| Lung | Grayscale CT slice in TIFF format | Finds candidate regions with an ensemble, classifies selected candidates and marks their locations. |
| Skin | Dermoscopy image | Uses EfficientNetB3 models to screen for abnormalities and classify flagged images. |
| Oral | Oral photograph, optional tissue image | Screens the photograph with MobileNetV2, classifies flagged images with EfficientNetB0 and accepts a separate histopathology image for tissue analysis. |

### Mammogram analysis

A full mammogram can contain small regions of interest. Resizing the entire image to a single 224 × 224 model input would discard detail. The breast pipeline instead keeps track of each patch’s position.

1. [Preprocessing](backend/app/utils/super_preprocessor.py) crops the tissue area, limits the long side to 1,024 pixels and extracts 224 × 224 patches with 50% overlap. It skips mostly black patches and adjusts local contrast.
2. [Inference](backend/app/services/inference.py) averages the five most suspicious first-stage scores, or all scores if fewer than five patches remain. When the image is flagged, the second model classifies the suspicious patches.
3. [Visualization](backend/app/routers/predict.py) averages overlapping first-stage scores and blends them with the mammogram. The overlay shows which patches scored highly for abnormality. It does not trace lesion boundaries.

## Lung model evaluation

On the same 526 validation slices, the lung model correctly classified five more malignant slices at 512 × 512 than at 224 × 224. It also classified 23 normal slices as malignant, up from 12 at the smaller size.

| Input size | Three-class accuracy | Malignant recall |
| --- | ---: | ---: |
| 224 × 224 | 82.51% | 50/57 (87.72%) |
| 512 × 512 | 81.56% | 55/57 (96.49%) |

The [source model evaluation](backend/lung_v3/runtime/reports/source_v3_equivalence.json) includes both confusion matrices. A separate [six-sample check](backend/lung_v3/runtime/verify_samples.py) tests whether the packaged Keras models reproduce saved predictions. This repository does not include equivalent validation reports for breast, skin or oral imaging.

## Team

**Faculty of Computing and Technology, University of Kelaniya** · 2025–2026

**Project lead and platform engineering**

[W.A.G. Menaka](https://github.com/gimsonic) designed the system architecture, built the frontend and backend, integrated the team’s models, and managed deployment and hosting.

| Model development | Contributors |
| --- | --- |
| Mammography | W.A.G. Menaka |
| Lung CT | J.V. Senanayake |
| Dermoscopy | D.T. Kularathne |
| Oral photography and histopathology | G.S.M. Gallaba and H.C.P. Kanishka |

## Run locally

You can explore the Next.js interface without model weights. Running predictions requires the FastAPI backend and the corresponding TensorFlow/Keras weights. The repository excludes trained weights and training datasets. Use only de-identified sample images.

From the repository root, start the frontend with Node.js and npm. In `frontend/.env.local`, set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000` before starting so requests go to your local API.

```sh
cd frontend
npm ci
npm run dev -- --webpack
```

Open [the analysis workspace](http://localhost:3000/detect). To run predictions, expand the setup instructions below.

<details>
<summary><strong>Backend setup and model requirements</strong></summary>

In a second terminal, start from the repository root. These commands use Python 3.12 on Windows.

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

- **Breast, skin and oral** weights belong in `backend/models/` under the filenames in [the model configuration](backend/app/config.py). Restart the API after adding weights. If a model fails to load, the API can return placeholder labels with `is_mock: true`. Discard those results.
- **Lung** uses a separate Python 3.13 environment. Place both [required Keras files](backend/lung_v3/runtime/README.md) in `backend/lung_v3/runtime/` and run `lung_v3\setup_windows.cmd` from the backend directory. The worker expects an appropriately windowed CT slice in TIFF format.
- **API reference** is available at [localhost:8000/docs](http://localhost:8000/docs). The optional text synopsis falls back to templates when Gemini is unavailable.

</details>
