# aiseval — AISEval 参考实现

**AISEval** 是面向 AI4S 协作平台（形式化题桌、开放科研中继、集体自动科研）的**规范性评测标准** + 离线参考打分器。

它**故意不**产出单一「模型智商分」，而是强制三本账（认可 / 积分 / 责任）与三轴（模型 / 舰队 / 平台），综合 Shoal、OmniScientist/OSP、AstaBench、Agora、MathBench 与哥德巴赫题桌的教训。

规范公开仓库：[`fxp/aiseval`](https://github.com/fxp/aiseval)。

## 安装

```bash
uv venv && source .venv/bin/activate && uv pip install -e ".[dev]"
```

**v1.1.0**：在 v1.0.0 之上增加 composite **秩稳定性**（权重 LOO + bootstrap）、Spearman **CI**、混杂灵敏度表、离线 **sandbox** 活探针夹具，以及本地 Lean `Model:` / 署名解析器。全榜评测夹具 `examples/goldbach_full_snapshot.json`（公开桌 L2：规则在 P4/P5 上失败）。

详见英文 `README.md`、规范性 `SPEC.md`，以及 `docs/survey.md`。
