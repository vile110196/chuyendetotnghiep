"""Temporal multi-behavior graph encoder. All state is reset on replay."""
import torch
from torch import nn
from torch.nn import functional as F


class Time2Vec(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.proj = nn.Linear(1, dim)

    def forward(self, d):
        out = self.proj(d[:, None])
        return torch.cat([out[:, :1], out[:, 1:].sin()], 1)


def grouped_softmax(score, dst, n):
    index = dst[:, None].expand_as(score)
    peak = score.new_full((n, score.size(1)), -torch.inf)
    peak.scatter_reduce_(0, index, score.detach(), reduce="amax")
    exp = (score - peak[dst]).exp()
    return exp / torch.zeros_like(peak).index_add_(0, dst, exp)[dst]


class TemporalLayer(nn.Module):
    def __init__(self, dim, heads):
        super().__init__()
        self.heads = heads
        self.att = nn.ModuleList(nn.Linear(3*dim, dim) for _ in range(4))
        self.key = nn.Parameter(torch.randn(4, dim) / dim**0.5)
        self.value = nn.ModuleList(nn.Linear(dim, dim, bias=False) for _ in range(4))
        self.fuse = nn.Sequential(nn.Linear(dim, dim), nn.Tanh(), nn.Linear(dim, 1))

    def forward(self, x, src, dst, b, phi, penalty):
        n, dim = x.shape
        messages, masks = [], []
        for r in range(4):
            sel = b == r
            s, d = src[sel], dst[sel]
            features = torch.cat([x[d], x[s], phi[sel]], dim=1)
            act = F.leaky_relu(self.att[r](features), 0.2)
            score = (act * self.key[r]).view(-1,self.heads,dim//self.heads).sum(2)
            score = score - penalty[sel, None]
            weights = grouped_softmax(score, d, n)
            val = self.value[r](x[s]).view(-1,self.heads,dim//self.heads)
            msg = (val * weights[:,:,None]).reshape(-1,dim)
            messages.append(x.new_zeros(n,dim).index_add_(0,d,msg))
            masks.append(torch.bincount(d,minlength=n)>0)
        stack = torch.stack(messages,1)
        mask = torch.stack(masks,1)
        logits = self.fuse(stack).squeeze(-1)
        beta = logits.masked_fill(~mask, -torch.finfo(x.dtype).max).softmax(1) * mask
        return (stack * beta[:,:,None]).sum(1), beta


class TAMB(nn.Module):
    """M0 with time encoding, per-behavior decay and temporal node memory."""

    def __init__(self, data, cfg):
        super().__init__()
        self.cfg = cfg
        self.nu = len(data.users)
        dim = cfg.dim
        self.initial = nn.Parameter(torch.randn(self.nu + len(data.items), dim) * 0.1)
        self.time = Time2Vec(dim)
        self.base = nn.Parameter(torch.zeros(4))
        self.layers = nn.ModuleList(TemporalLayer(dim, cfg.heads) for _ in range(cfg.layers))
        self.gru = nn.GRUCell(dim, dim)
        self.gate = nn.Linear(2 * dim, dim)
        self.q = nn.Parameter(torch.ones(4, dim))

    def reset(self):
        self.memory = self.output = self.initial.view_as(self.initial)
        self.stats = []

    def advance(self, edges, start, end):
        if not len(edges):
            return
        users, items, behavior, timestamps = edges.T
        if (timestamps < start).any() or (timestamps >= end).any():
            raise ValueError("Snapshot leakage")
        delay = ((end - timestamps).float() / 3600).log1p()
        phi = self.time(delay)
        rate = F.softplus(self.base[behavior])
        nodes, src = torch.unique(torch.cat([users, items + self.nu]), return_inverse=True)
        dst = src.roll(len(users))
        old = self.memory[nodes]
        current = old
        for layer in self.layers:
            current, attention = layer(current, src, dst, behavior.repeat(2), phi.repeat(2, 1),
                                       (rate * delay).repeat(2))
        long_term = self.gru(current, old)
        self.memory = self.memory.index_copy(0, nodes, long_term)
        gate = self.gate(torch.cat([long_term, current], 1)).sigmoid()
        combined = gate * long_term + (1 - gate) * current
        self.output = self.output.index_copy(0, nodes, combined)
        if not self.training:
            self.stats.append(dict(end=end, edges=len(edges), beta=attention.mean(0).tolist(),
                                   gate=gate.mean().item(), decay=rate.mean().item()))

    def vectors(self):
        return self.output[:self.nu], self.output[self.nu:]
