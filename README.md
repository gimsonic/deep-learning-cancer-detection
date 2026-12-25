![CurieSense AI — Deep learning for medical imaging](.github/curiesense.svg)

**CurieSense AI** brings four medical imaging workflows into one web application. Users select an image type, upload a sample and inspect the model’s predictions at each stage. Mammograms and lung CT slices also include visual overlays.

This second-year project was built by five students at the **University of Kelaniya, Faculty of Computing and Technology**. [Gimhana Menake](https://github.com/gimsonic) led the project, developed the full-stack application and breast imaging pipeline, and integrated the team’s models.

[Explore the pipelines](#imaging-pipelines) · [Run locally](#run-locally) · [Meet the team](#team)

![CurieSense analysis workspace showing the four imaging options and upload controls](.github/analysis.png)

> **Research prototype.** Use de-identified sample images only. The scores describe model outputs and have not been validated for clinical diagnosis.

## Imaging pipelines

| Workflow | Input | What the application does |
| --- | --- | --- |
| Breast | Mammogram | Scores overlapping tissue patches with two ResNet50 models and maps the first-stage scores back onto the image. |
| Lung | Grayscale CT slice in TIFF format | Finds candidate regions with an ensemble, classifies selected candidates and marks their locations. |
| Skin | Dermoscopy image | Uses EfficientNetB3 models to screen for abnormalities and classify flagged images. |
| Oral | Oral photograph, optional tissue image | Screens the photograph with MobileNetV2, classifies flagged images with EfficientNetB0 and accepts a separate histopathology image for tissue analysis. |

### How a mammogram becomes a heatmap

A full mammogram can contain small regions of interest. Resizing the entire image to a single 224 × 224 model input would discard detail. The breast pipeline instead keeps track of each patch’s position.

1. [Preprocessing](backend/app/utils/super_preprocessor.py) crops the tissue area, limits the long side to 1,024 pixels and extracts 224 × 224 patches with 50% overlap. It skips mostly black patches and adjusts local contrast.
2. [Inference](backend/app/services/inference.py) averages the five most suspicious first-stage scores, or all scores if fewer than five patches remain. When the image is flagged, the second model classifies the suspicious patches.
3. [Visualization](backend/app/routers/predict.py) averages overlapping first-stage scores and blends them with the mammogram. The overlay shows which patches scored highly for abnormality. It does not trace lesion boundaries.

## Run locally

The **Next.js and TypeScript** interface can be explored without model weights. **FastAPI** handles image processing and **TensorFlow/Keras** inference. Trained weights and training datasets are excluded from Git.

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

## Evaluation and limitations

The [lung evaluation report](backend/lung_v3/runtime/reports/source_v3_equivalence.json) illustrates a trade-off. At the larger input size, the source model identified more malignant validation slices, while overall three-class accuracy fell slightly.

| Input size | Accuracy across 526 labeled slices | Malignant recall |
| --- | ---: | ---: |
| 224 × 224 | 82.51% | 50/57 (87.72%) |
| 512 × 512 | 81.56% | 55/57 (96.49%) |

These are slice-level validation results for the lung pipeline only. The [six packaged examples](backend/lung_v3/runtime/verify_samples.py) check whether the runtime reproduces saved predictions. They do not measure accuracy on new patients. Comparable evaluation reports for the other three workflows are not included here.

## Team

| Contributor | Contribution |
| --- | --- |
| [Gimhana Menake](https://github.com/gimsonic) · [LinkedIn](https://www.linkedin.com/in/gimhana-menake-586752282/) | Project lead, full-stack development, model integration and breast imaging |
| J. V. Senanayake | Lung imaging |
| D. T. Kularathne | Skin imaging |
| G. S. M. Gallaba | Oral cancer research |
| H. C. P. Kanishka | Oral cancer research |
