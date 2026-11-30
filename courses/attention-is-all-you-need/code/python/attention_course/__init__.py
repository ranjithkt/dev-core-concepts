"""PyTorch mirror of the Rust crate `attention_course`.

Every function here computes the same thing as its Rust twin, written the way you would
write it in real-world PyTorch. `check_against_rust.py` (one folder up) runs both and
compares them number by number.

We switch PyTorch to float64 so results match the Rust f64 code to ~15 digits. Real
models train in float32, bfloat16 or smaller; the math is identical.
"""

import torch

torch.set_default_dtype(torch.float64)
