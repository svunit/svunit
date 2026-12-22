# Copilot instructions

When modifying a file with an existing copyright header, update its year to
include the current year, preserving the original start year and attribution.

Within each changelog release, including Unreleased, order sections as: Added,
Changed, Deprecated, Removed, Fixed, Security.

For issue and pull request references in changelog entries, use a single
parenthesized, comma-separated list, for example `(#383, #384)`. GitHub issue
and pull request references do not need explicit link definitions.

Commit changelog updates separately from other changes.

Enclose code identifiers in commit messages in backticks.

For commits updating agent instructions, start the message with
`Instruct agents to` and describe the instruction.
