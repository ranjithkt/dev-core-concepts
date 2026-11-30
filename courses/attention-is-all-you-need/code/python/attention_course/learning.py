"""Learning by gradient descent (chapter 03): the same tiny problems as the Rust crate,
but here PyTorch's autograd computes every gradient for us."""

import torch


def line_fit(steps: int, lr: float = 0.05) -> tuple[float, float]:
    # ANCHOR: line_fit
    xs = torch.tensor([0.0, 1.0, 2.0, 3.0])
    ys = 2 * xs + 1
    w = torch.zeros((), requires_grad=True)  # "track every operation on me"
    b = torch.zeros((), requires_grad=True)
    for _ in range(steps):
        loss = ((w * xs + b - ys) ** 2).mean()
        loss.backward()  # autograd: fills w.grad and b.grad (the slopes)
        with torch.no_grad():  # the update itself must not be tracked
            w -= lr * w.grad
            b -= lr * b.grad
            w.grad.zero_()
            b.grad.zero_()
    # ANCHOR_END: line_fit
    return w.item(), b.item()


# ANCHOR: xor_mlp
class TinyMlp(torch.nn.Module):
    """p = sigmoid(tanh(x W1 + b1) W2 + b2), the same network as the Rust TinyMlp."""

    def __init__(self, w1, b1, w2, b2):
        super().__init__()
        # nn.Linear stores its weight as (out, in), so transpose our (in, out) matrices.
        self.hidden = torch.nn.Linear(2, len(b1))
        self.out = torch.nn.Linear(len(b1), 1)
        with torch.no_grad():
            self.hidden.weight.copy_(torch.tensor(w1).T)
            self.hidden.bias.copy_(torch.tensor(b1))
            self.out.weight.copy_(torch.tensor(w2).T)
            self.out.bias.fill_(b2)

    def forward(self, x):
        return torch.sigmoid(self.out(torch.tanh(self.hidden(x)))).squeeze(-1)
# ANCHOR_END: xor_mlp


def xor_gradients(net: TinyMlp, x, y):
    # ANCHOR: autograd
    loss = torch.nn.functional.binary_cross_entropy(net(x), y)
    loss.backward()  # one line replaces the whole hand-written backprop
    # ANCHOR_END: autograd
    return loss, net


def train_xor(net: TinyMlp, x, y, steps: int = 3000, lr: float = 0.5):
    opt = torch.optim.SGD(net.parameters(), lr=lr)
    for _ in range(steps):
        opt.zero_grad()
        torch.nn.functional.binary_cross_entropy(net(x), y).backward()
        opt.step()
    return net
