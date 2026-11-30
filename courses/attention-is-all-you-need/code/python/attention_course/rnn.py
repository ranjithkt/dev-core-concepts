"""The recurrent network the Transformer replaced (chapter 06)."""

import torch


# ANCHOR: rnn_forward
def rnn_forward(x, w_x, w_h, b):
    """h_t = tanh(x_t W_x + h_{t-1} W_h + b): a Python loop over time, by necessity."""
    h = torch.zeros(1, w_h.shape[1])
    states = []
    for t in range(x.shape[0]):  # step t waits for step t-1: no parallelism here
        h = torch.tanh(x[t : t + 1] @ w_x + h @ w_h + b)
        states.append(h)
    return torch.cat(states)
# ANCHOR_END: rnn_forward


# ANCHOR: rnn_builtin
def rnn_builtin(x, w_x, w_h, b):
    """The same network with torch.nn.RNN (weights stored transposed, two bias vectors)."""
    rnn = torch.nn.RNN(input_size=w_x.shape[0], hidden_size=w_h.shape[1], batch_first=True)
    with torch.no_grad():
        rnn.weight_ih_l0.copy_(w_x.T)
        rnn.weight_hh_l0.copy_(w_h.T)
        rnn.bias_ih_l0.copy_(b)
        rnn.bias_hh_l0.zero_()
    states, _ = rnn(x[None])  # add a batch dimension
    return states[0]
# ANCHOR_END: rnn_builtin


def gradient_through_time(w: float, h0: float, steps: int) -> float:
    """d h_T / d h_0 for h_t = tanh(w h_{t-1}), computed by autograd."""
    h0_t = torch.tensor(h0, requires_grad=True)
    h = h0_t
    for _ in range(steps):
        h = torch.tanh(w * h)
    h.backward()
    return h0_t.grad.item()
