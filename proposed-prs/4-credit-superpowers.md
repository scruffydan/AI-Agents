Credit superpowers for three adapted skills

brainstorming, systematic-debugging, and verification-before-completion
were imported from obra/superpowers in f396b7e and rewritten since.
Unlike the other adapted skills, they carried no upstream link, license
copy, or notice row.

Each now links its upstream file, has an unchanged copy of the upstream
MIT license beside SKILL.md, and appears in THIRD_PARTY_NOTICES.md. Each
link is pinned to the last upstream commit that changed the file before
the import. The upstream files at those pins have the same line counts
as the files f396b7e added (54, 296, and 139).

upstream.py will now report these three files when they change
upstream.

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
