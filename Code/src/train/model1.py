"""Fit Model 1 on development folds, then refit the selected epoch on all development patients."""

import json
from pathlib import Path

import numpy as np
import torch
import yaml
from torch.nn import functional as F

from src.data.augmentation import training_views
from src.data.download import load_config
from src.data.preprocessing import PreparedTrainingView, RGBTransform
from src.data.splits import read_fold_assignments
from src.models.model1 import Model1
from src.utils import DEFAULT_CONFIG_PATH


def masked_loss(logits, positive, eligible):
    """Give excluded pixels no contribution to either term."""
    logits = logits[eligible]
    target = positive[eligible].float()
    scores = logits.sigmoid()
    dice = (2 * (scores * target).sum() + 1) / (scores.sum() + target.sum() + 1)
    return F.binary_cross_entropy_with_logits(logits, target) + 1 - dice


def view_loss(model: Model1, view: PreparedTrainingView):
    logits = model(torch.from_numpy(view.tensor)[None])[0]
    return masked_loss(logits, torch.from_numpy(view.positive), torch.from_numpy(view.eligible))


def fit(train, validation, settings, epochs):
    torch.manual_seed(settings["seed"])
    rng = np.random.default_rng(settings["seed"])
    model = Model1(pretrained=True)
    optimizer = torch.optim.Adam(model.parameters(), lr=settings["learning_rate"])
    losses = []
    for epoch in range(epochs):
        model.train()
        for i in rng.permutation(len(train)):
            optimizer.zero_grad()
            loss = view_loss(model, train[i])
            if not torch.isfinite(loss):
                raise ValueError("Non-finite training loss")
            loss.backward()
            optimizer.step()
        model.eval()
        if validation:
            with torch.inference_mode():
                losses.append(float(np.mean([view_loss(model, v).item() for v in validation])))
        print(f"Epoch {epoch + 1}/{epochs} complete", flush=True)
    return model, losses


def select_epoch(views, folds, settings):
    history = []
    for fold in sorted(set(folds.values())):
        train = [v for v in views if folds[v.patient_id] != fold]
        validation = [v for v in views if folds[v.patient_id] == fold and v.rotation_degrees == 0]
        if not train or not validation:
            raise ValueError(f"Fold {fold} lacks eligible training or validation pixels")
        print(f"Fold {fold}, {len(validation)} eligible validation patients", flush=True)
        _, losses = fit(train, validation, settings, settings["epochs"])
        history.append(dict(fold=fold, eligible_validation=[v.patient_id for v in validation],
                            invasive_validation=[v.patient_id for v in validation if v.positive.any()],
                            validation_losses=losses))

    # Minimize mean fold validation loss, choosing the earliest epoch on ties.
    epoch = int(np.argmin(np.mean([r["validation_losses"] for r in history], axis=0))) + 1
    return epoch, history


def save_artifact(output: Path, model: Model1, report: dict) -> None:
    temporary = output.with_suffix(".tmp")
    torch.save(dict(weights=model.state_dict(), report=report), temporary)
    temporary.replace(output)
    output.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def main(path: Path = DEFAULT_CONFIG_PATH):
    config = yaml.safe_load(path.read_text())
    settings = config["training"]
    dataset = load_config(path)
    output = dataset.root / settings["artifact"]
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.hub.set_dir(str(output.parent / "pretrained"))
    torch.set_num_threads(settings["threads"])
    transform = RGBTransform.from_config(path)
    folds = read_fold_assignments(dataset.fold_manifest, dataset.development_folds)

    # Cache only deterministic transforms. Split by patient before choosing training rotations.
    views = [transform.training_view(v) for v in training_views(validation_fold=None, config_path=path)]
    views = [v for v in views if v.eligible.any()]
    epoch, history = select_epoch(views, folds, settings)
    model, _ = fit(views, [], settings, epoch)
    report = dict(architecture="U-Net with frozen SqueezeNet1_1 IMAGENET1K_V1",
                  settings=settings, preprocessing=config["preprocessing"], fold_membership=folds,
                  folds=history, selected_epoch=epoch, torch_version=str(torch.__version__),
                  selection="Earliest minimum mean fold validation loss; refit all development patients")
    save_artifact(output, model, report)


if __name__ == "__main__":
    main()
