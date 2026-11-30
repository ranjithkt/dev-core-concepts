"""Cost arithmetic: Table 1 (chapter 14), Table 2's FLOPs (chapter 17), scaling (chapter 20)."""

# ANCHOR: table1
def self_attention_ops(n, d):
    return n * n * d  # every pair of positions, d-wide dot products


def recurrent_ops(n, d):
    return n * d * d  # n sequential d x d matrix-vector products
# ANCHOR_END: table1


# ANCHOR: flops
def paper_training_flops(hours, gpus, tflops_per_gpu):
    """Footnote 5: time x GPUs x sustained FLOPS (9.5 TFLOPS for a P100)."""
    return hours * 3600 * gpus * tflops_per_gpu * 1e12


def six_n_d(params, tokens):
    """Modern rule of thumb: about 6 FLOPs per parameter per training token."""
    return 6 * params * tokens
# ANCHOR_END: flops


def chinchilla_split(compute):
    n = (compute / 120) ** 0.5
    return n, 20 * n
