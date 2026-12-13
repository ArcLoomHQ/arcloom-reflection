"""Draft, review and revise using one model and no tool executions."""

from dataclasses import dataclass
from typing import Union

from arcloom import Profile, Run, Stage
from arcloom.contracts import Context, Decision, Feedback, Reply, ToolCall


@dataclass(frozen=True)
class Revision:
    draft: str
    review: str


class Reflection:
    """Run three model turns, forwarding requests for user input and failures."""

    name = "reflection@1"

    def step(self, session: Run, stage: Stage) -> Union[Stage, Reply]:
        if stage.name == "start":
            guidance = "起草答复。只提交草稿。"
        elif stage.name == "review":
            guidance = f"审阅草稿。指出需要修改的地方。\n草稿\n{stage.data}"
        elif stage.name == "revise" and isinstance(stage.data, Revision):
            guidance = (
                "根据审阅意见修订草稿。只提交最终答复。\n"
                f"草稿\n{stage.data.draft}\n审阅意见\n{stage.data.review}"
            )
        else:
            raise ValueError(f"Invalid reflection stage: {stage.name}")

        action = session.decide(feedback=Feedback(guidance), include_tools=False)
        if isinstance(action, ToolCall):
            return Reply("Reflection requires a text reply.", "failed")
        if action.status != "completed":
            return action
        if stage.name == "start":
            return Stage("review", action.text)
        if stage.name == "review":
            return Stage("revise", Revision(str(stage.data), action.text))
        return action


reflection = Reflection()


class SummaryDemo:
    """Deterministic responses for the bundled timeout summary example."""

    name = "mock-summary@1"

    def decide(self, context: Context) -> Decision:
        latest = context.history[-1] if context.history else None
        if isinstance(latest, Feedback) and latest.message.startswith("审阅草稿"):
            return Decision(Reply("保留超时和重试成功，删去重复表述。"))
        if isinstance(latest, Feedback) and latest.message.startswith("根据审阅意见"):
            return Decision(Reply("查单超时，重试成功。"))
        return Decision(Reply("查单服务发生了一次超时，随后再次发起查询，第二次查询成功。"))


def demo_profile() -> Profile:
    """Build the offline example through the installed strategy entry point."""
    return Profile("reflection-demo@1", model=SummaryDemo(), strategy="reflection")
