Replace generic advice in the brainstorm agent prompt

Most of the brainstorm prompt told the model things it already does
("think outside the box", "ask what if"). It also listed good uses for
the agent, which only helps before the agent is chosen, and it told the
Claude build to get approval for shell commands it cannot run.

The prompt now states what to do and what to return: read enough code
to ground the ideas, produce distinct directions including one that
questions an assumption, and report grouped ideas with a benefit and
cost each. The shell sentence applies only where a shell exists. The
read-only rule, the closing summary, and the out-of-scope section are
kept. The body drops from 290 to 216 words.

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
