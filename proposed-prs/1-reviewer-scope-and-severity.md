Give reviewers their scope and a shared severity scale

Claude reviewers get only Read, Glob, and Grep, so they cannot compute a
diff or read history. The simplifier still defaulted to "recently
modified code", and the code-review skill only told the parent to pass
"the target". Reviewers also ranked findings by a severity nobody
defined, so parallel reviewers could rank the same issue differently.

The code-review skill now tells the parent to pass changed paths with
line ranges or the diff text. The shared reviewer intro tells reviewers
to report a missing scope instead of guessing, and defines one
four-level severity scale.

The intro also takes over two lines that five reviewers repeated: judge
against the repository's conventions, and flag adjacent issues to the
parent. The code-review skill no longer restates the blast-radius
agent's own contract.

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
