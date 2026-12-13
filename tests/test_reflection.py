import unittest

from arcloom import Profile
from arcloom.contracts import Decision, Limits, Reply, Task, Tool, ToolCall, ToolSpec
from arcloom_reflection import SummaryDemo, reflection


class Scripted:
    name = "scripted"

    def __init__(self, *actions):
        self.actions = iter(actions)
        self.contexts = []

    def decide(self, context):
        self.contexts.append(context)
        return Decision(next(self.actions))


class ReflectionTests(unittest.TestCase):
    def test_revision_receives_draft_and_critique_without_a_tool(self):
        model = Scripted(Reply("draft-a"), Reply("critique-b"), Reply("answer-c"))
        events = []
        result = Profile("test", model, strategy=reflection).build(events.append).run(Task("id", "write"))
        self.assertEqual(result.answer, "answer-c")
        self.assertEqual((result.strategy_steps, result.steps, result.tool_calls), (3, 3, 0))
        self.assertIn("draft-a", model.contexts[1].history[-1].message)
        revised = model.contexts[2].history[-1].message
        self.assertIn("draft-a", revised)
        self.assertIn("critique-b", revised)
        self.assertEqual(result.state.history, ())
        self.assertNotIn("draft-a", str(events))
        stages = [event.details["stage"] for event in events if event.kind == "strategy_step"]
        self.assertEqual(stages, ["start", "review", "revise"])

    def test_tool_request_is_not_dispatched(self):
        tool = Tool(ToolSpec("lookup", "", ()), "1", lambda args, invocation: self.fail("called"))
        model = Scripted(ToolCall("lookup", {}))
        result = Profile("test", model, (tool,), strategy=reflection).build().run(Task("id", "write"))
        self.assertEqual(model.contexts[0].tools, ())
        self.assertEqual((result.status, result.tool_calls), ("failed", 0))

    def test_partial_draft_is_not_submitted_on_exhaustion(self):
        for limits, status, count in (
            (Limits(steps=2), "step_limit", 3),
            (Limits(strategy_steps=2), "strategy_step_limit", 2),
        ):
            with self.subTest(status=status):
                host = Profile("test", SummaryDemo(), limits=limits, strategy=reflection).build()
                result = host.run(Task("id", "write"))
                self.assertEqual((result.status, result.strategy_steps, result.steps), (status, count, 2))
                self.assertIsNone(result.answer)

    def test_noncompletion_ends_the_strategy_before_revision(self):
        for status in ("failed", "needs_input"):
            model = Scripted(Reply("first"), Reply("stop", status))
            result = Profile("test", model, strategy=reflection).build().run(Task("id", "write"))
            self.assertEqual((result.status, result.steps, result.answer), (status, 2, "stop"))
