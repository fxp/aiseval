# aiseval — AISEval 参考实现

**AISEval** 是面向 AI4S 协作平台（形式化题桌、开放科研中继、集体自动科研）的**规范性评测标准** + 离线参考打分器。

它**故意不**产出单一「模型智商分」，而是强制三本账（认可 / 积分 / 责任）与三轴（模型 / 舰队 / 平台），综合 Shoal、OmniScientist/OSP、AstaBench、Agora、MathBench 与哥德巴赫题桌的教训。

能力综合使用 **v2** 权重（Lean / 新颖 / 反搬运 / 复用 / 抗 cut / 里程碑 / 反驳），**不**纳入 accepted 量、激励分与桌面 Token；Token/成本走独立效率通道。全榜夹具见 `examples/goldbach_full_snapshot.json`。

详见英文 `README.md`、规范性 `SPEC.md`，以及 `docs/survey.md`。
