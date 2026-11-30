"""The paper's own tables, transcribed once from arXiv:1706.03762v7 so every chapter quotes
the same numbers. These are inputs from the paper, not computed results."""

# Table 2: BLEU on newstest2014 and training cost in FLOPs. None = not reported.
TABLE2 = [
    # model, BLEU EN-DE, BLEU EN-FR, cost EN-DE, cost EN-FR
    ("ByteNet [18]", 23.75, None, None, None),
    ("Deep-Att + PosUnk [39]", None, 39.2, None, 1.0e20),
    ("GNMT + RL [38]", 24.6, 39.92, 2.3e19, 1.4e20),
    ("ConvS2S [9]", 25.16, 40.46, 9.6e18, 1.5e20),
    ("MoE [32]", 26.03, 40.56, 2.0e19, 1.2e20),
    ("Deep-Att + PosUnk Ensemble [39]", None, 40.4, None, 8.0e20),
    ("GNMT + RL Ensemble [38]", 26.30, 41.16, 1.8e20, 1.1e21),
    ("ConvS2S Ensemble [9]", 26.36, 41.29, 7.7e19, 1.2e21),
    ("Transformer (base model)", 27.3, 38.1, 3.3e18, 3.3e18),
    ("Transformer (big)", 28.4, 41.8, 2.3e19, 2.3e19),
]

# Table 3: variations on newstest2013 (development set). Only the changed columns are given;
# everything else equals the base row. params in millions; None = the paper leaves the cell
# blank (its caption: "Unlisted values are identical to those of the base model").
TABLE3_BASE = dict(N=6, d_model=512, d_ff=2048, h=8, d_k=64, d_v=64, P_drop=0.1, eps_ls=0.1, steps="100K", PPL=4.92, BLEU=25.8, params=65)
TABLE3 = [
    ("base", {}, 4.92, 25.8, 65),
    ("(A)", dict(h=1, d_k=512, d_v=512), 5.29, 24.9, None),
    ("(A)", dict(h=4, d_k=128, d_v=128), 5.00, 25.5, None),
    ("(A)", dict(h=16, d_k=32, d_v=32), 4.91, 25.8, None),
    ("(A)", dict(h=32, d_k=16, d_v=16), 5.01, 25.4, None),
    ("(B)", dict(d_k=16), 5.16, 25.1, 58),
    ("(B)", dict(d_k=32), 5.01, 25.4, 60),
    ("(C)", dict(N=2), 6.11, 23.7, 36),
    ("(C)", dict(N=4), 5.19, 25.3, 50),
    ("(C)", dict(N=8), 4.88, 25.5, 80),
    ("(C)", dict(d_model=256, d_k=32, d_v=32), 5.75, 24.5, 28),
    ("(C)", dict(d_model=1024, d_k=128, d_v=128), 4.66, 26.0, 168),
    ("(C)", dict(d_ff=1024), 5.12, 25.4, 53),
    ("(C)", dict(d_ff=4096), 4.75, 26.2, 90),
    ("(D)", dict(P_drop=0.0), 5.77, 24.6, None),
    ("(D)", dict(P_drop=0.2), 4.95, 25.5, None),
    ("(D)", dict(eps_ls=0.0), 4.67, 25.3, None),
    ("(D)", dict(eps_ls=0.2), 5.47, 25.7, None),
    ("(E)", dict(positional="learned embedding instead of sinusoids"), 4.92, 25.7, None),
    ("big", dict(d_model=1024, d_ff=4096, h=16, P_drop=0.3, steps="300K"), 4.33, 26.4, 213),
]

# Table 4: English constituency parsing, WSJ section 23 F1.
TABLE4 = [
    ("Vinyals & Kaiser et al. (2014) [37]", "WSJ only, discriminative", 88.3),
    ("Petrov et al. (2006) [29]", "WSJ only, discriminative", 90.4),
    ("Zhu et al. (2013) [40]", "WSJ only, discriminative", 90.4),
    ("Dyer et al. (2016) [8]", "WSJ only, discriminative", 91.7),
    ("Transformer (4 layers)", "WSJ only, discriminative", 91.3),
    ("Zhu et al. (2013) [40]", "semi-supervised", 91.3),
    ("Huang & Harper (2009) [14]", "semi-supervised", 91.3),
    ("McClosky et al. (2006) [26]", "semi-supervised", 92.1),
    ("Vinyals & Kaiser et al. (2014) [37]", "semi-supervised", 92.1),
    ("Transformer (4 layers)", "semi-supervised", 92.7),
    ("Luong et al. (2015) [23]", "multi-task", 93.0),
    ("Dyer et al. (2016) [8]", "generative", 93.3),
]


def table3_rows(group: str):
    return [r for r in TABLE3 if r[0] == group]
