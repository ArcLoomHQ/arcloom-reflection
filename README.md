# arcloom-reflection

独立的 ArcLoom 执行策略。同一个模型先起草答复，再针对草稿给出审阅意见，最后同时读取草稿和意见生成修订稿。每轮隐藏工具说明，收到工具请求时以 `failed` 结束。模型要求补充信息时直接返回 `needs_input`。

## 安装和验证

在仓库根目录运行，假设 ArcLoom 内核在同级目录。Python 3.9+。

```shell
python -m pip install ../arcloom .
python -m unittest discover -s tests -v
```

```python
from arcloom import Profile
from arcloom.contracts import Task
from arcloom_reflection import SummaryDemo

profile = Profile("summary", model=SummaryDemo(), strategy="reflection")
events = []
result = profile.build(events.append).run(Task("example", "概括查单超时后重试成功。"))
assert (result.strategy_steps, result.steps, result.tool_calls) == (3, 3, 0)
assert result.answer == "查单超时，重试成功。"
```

`SummaryDemo` 只为这条示例提供固定响应。接入业务时传入自己的模型。可直接传 `strategy=Reflection()`，按名称选择则由宿主加载 `arcloom.strategies` 下的 `reflection` 实例。

正常路径依次执行 `start → review → revise`。`Limits(strategy_steps=2)` 在调度第三阶段前停止，`Limits(steps=2)` 在第三阶段调用模型前停止。两种结果的 `answer` 都为 `None`。结束检查拒绝修订稿时，在剩余预算内再次修订。

若另装了 `arcloom-cli`，可用 `python -m arcloom_cli "概括查单超时后重试成功。" --profile reflection-demo` 查看终端输出和轨迹路径。
