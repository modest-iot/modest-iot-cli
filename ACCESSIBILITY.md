# Accessibility

Modest IoT CLI is not yet implemented. Accessibility is a design requirement for the future command-line experience and its documentation, not a claim that the current repository or a released CLI has been audited.

## Intended CLI practices

As the CLI is implemented, it should:

- Present essential information in plain text and avoid relying on color, symbols, or visual alignment alone to communicate meaning.
- Use clear, actionable error messages that identify the problem and, when possible, explain a next step.
- Respect terminal capabilities and user preferences, including reduced or disabled color output where supported.
- Keep prompts understandable to keyboard-only users and provide non-interactive options for automation where appropriate.
- Provide stable machine-readable output for supported workflows, including the planned `--json` interface, without requiring a human to parse decorative terminal output.
- Avoid unnecessary animation, rapid screen updates, and overly wide output that is difficult to read with magnification or reflow.

## Documentation practices

Project documentation should use descriptive headings, meaningful link text, and concise language. Images should have useful alternative text when they convey information; decorative images should not add redundant descriptions. Tables should be used only when their relationships are easier to understand in tabular form than in prose or lists.

## Feedback

If you encounter an accessibility barrier in project documentation or future CLI behavior, please report it through the project’s GitHub issue or discussion channel when available. Include the affected workflow and environment details that you are comfortable sharing; please do not include sensitive personal information.