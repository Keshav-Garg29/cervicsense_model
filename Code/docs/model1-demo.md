# Model 1 browser demo

From the Code directory in PowerShell, activate the project environment and run the server.

```powershell
. .\vk26\Scripts\Activate.ps1
python -m src.demo_server
```

Open http://127.0.0.1:8000, choose a whole-cervix RGB PNG or JPEG, leave **Trained Model 1** selected, and click **Run demo**. The server loads `results/model1/model1.pt` at startup. The checkpoint contains the weights, normalization, resize settings and provisional display threshold. A score of 0.5 flags a pixel for the demo. Each eight-connected group of flagged pixels gets its own box on the original photo.

## Reproduce training

The checkpoint and its JSON training record are generated locally under `results/model1/`. To generate them in a prepared checkout, run the following commands with `vk26` active. The data preparation command verifies the split and creates the development-fold manifest. The first training run needs access to the official torchvision encoder weights.

```powershell
python -m pip install -r requirements.txt
python -m src.data.download
python -m src.train.model1
```

Model 1 uses a frozen ImageNet SqueezeNet 1.1 encoder and a trainable U-Net decoder. Each fold fits up to two epochs using Adam, learning rate 0.0003, one whole photo per step, and seed 26. Validation uses each eligible patient's unrotated photo. The final fit uses all supervised development patients for the epoch count with the lowest mean validation loss across the five folds. See `model1.json` for fold membership, patients contributing supervision, both epoch losses and the selected epoch.

## Repeat the browser check

With the checkpoint present and Chrome installed, run the following command. The suite starts its own server and prints the image and observed result for the real checkpoint. Controlled responses check placement at desktop and narrow viewport widths and exercise the empty and failure states.

```powershell
python -m unittest discover -s tests/frontend -v
```

## Recorded development demo

The selected checkpoint (SHA-256 `8187f5e38114d0274a45cae7997d5995b0b53049f08f20699f6a644ab037eb69`) used epoch 2. Of 63 development patients, 23 supplied eligible training pixels. Four had invasive annotations, all in validation folds 2 and 4.

Uploading `data/raw/HyCervix/Patient_33/Patient_33_RGB.png` (801 × 801) with the trained checkpoint returned **No region flagged**. The browser displayed the original photo. This development image has invasive annotations and contributed to the final fit, so the demo records a missed marking at the provisional cutoff. The full suite passed 31 tests, including controlled box placement and the trained-checkpoint workflow.
