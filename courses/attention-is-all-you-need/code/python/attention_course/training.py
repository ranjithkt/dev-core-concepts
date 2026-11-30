"""Training ingredients (chapter 15): Adam, the warmup schedule, label smoothing."""

import torch
import torch.nn.functional as F


# ANCHOR: transformer_lr
def transformer_lr(step: int, d_model: int = 512, warmup: int = 4000) -> float:
    """lrate = d_model^-0.5 * min(step^-0.5, step * warmup^-1.5)  (equation 3)"""
    if step == 0:
        return 0.0
    return d_model ** -0.5 * min(step ** -0.5, step * warmup ** -1.5)


# In a real training loop the schedule rides on top of the optimizer:
# opt = torch.optim.Adam(model.parameters(), lr=1.0, betas=(0.9, 0.98), eps=1e-9)
# sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: transformer_lr(s))
# ...then call opt.step(); sched.step() once per batch.
# ANCHOR_END: transformer_lr


def valley(p):
    return 5 * p[0] ** 2 + 0.5 * p[1] ** 2


def run_optimizer(name: str, steps: int = 40) -> list[tuple[float, float]]:
    # ANCHOR: optimizers
    p = torch.tensor([1.0, 1.0], requires_grad=True)
    opt = {
        "sgd": lambda: torch.optim.SGD([p], lr=0.18),
        "momentum": lambda: torch.optim.SGD([p], lr=0.05, momentum=0.9),
        "adam": lambda: torch.optim.Adam([p], lr=0.1, betas=(0.9, 0.98), eps=1e-9),  # the paper's
    }[name]()
    path = [tuple(p.tolist())]
    for _ in range(steps):
        opt.zero_grad()
        valley(p).backward()
        opt.step()
        path.append(tuple(p.tolist()))
    # ANCHOR_END: optimizers
    return path


# ANCHOR: label_smoothing
def smoothed_targets(vocab: int, target: int, eps: float) -> torch.Tensor:
    t = torch.full((vocab,), eps / vocab)
    t[target] += 1.0 - eps
    return t


# Built-in: the same smoothing inside the loss function.
loss_fn = torch.nn.CrossEntropyLoss(label_smoothing=0.1)
# ANCHOR_END: label_smoothing


def smoothed_loss(logits, target: int, eps: float) -> torch.Tensor:
    return F.cross_entropy(logits[None], torch.tensor([target]), label_smoothing=eps)
