# arcloom-reflection

通过起草、审阅和修订三个阶段完成一次无工具的反思任务。

**Python 3.9+** · [版本 0.1.0](pyproject.toml) · [源码](src/) · [ArcLoom 内核](https://github.com/ArcLoomHQ/arcloom) · [Apache-2.0](LICENSE)

## 安装

在 [ArcLoomHQ](https://github.com/ArcLoomHQ) 下检出以下依赖仓库，与本仓库放在同一级目录。安装命令包含下方示例和测试所需的本地组件。

[arcloom](https://github.com/ArcLoomHQ/arcloom)

激活虚拟环境，在本仓库根目录执行。

```shell
python -m pip install ../arcloom .
```

## 快速开始

用安装包自带的离线模型运行三次决策。将以下代码保存到临时目录下的 `demo.py`，用当前环境执行 `python demo.py`。

```python
from arcloom.contracts import Task
from arcloom_reflection import demo_profile

result = demo_profile().build().run(Task("r", "概括一次超时后的成功重试"))
print(result.status, result.steps, result.tool_calls)
```

预期输出

```text
completed 3 0
```

## 使用说明

独立的 ArcLoom 执行策略。同一个模型先起草答复，再针对草稿给出审阅意见，最后同时读取草稿和意见生成修订稿。每轮隐藏工具说明，收到工具请求时以 `failed` 结束。模型要求补充信息时直接返回 `needs_input`。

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

## 测试与验证

在仓库根目录运行[测试用例](tests/)。

```shell
python -m unittest discover -s tests -v
```

上面的快速示例和回归测试不需要远程模型凭据。提交问题时请附上 Python 版本、最小输入和预期结果，并删去本地凭据与用户数据。

## 许可证

本项目采用 [Apache License 2.0](LICENSE)，SPDX 标识为 `Apache-2.0`。
