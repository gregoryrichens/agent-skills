# Handoff kinds

Every handoff has a `kind` in its frontmatter. Each rule below is marked either **checked by validate-handoff** or **judgment**. A handoff can pass validation and still break a judgment rule.

## feature

Use for new behaviour.

- The handoff must describe the behaviour and give done checks that exercise it. (judgment)
- The engineer must build it and add tests for it. (judgment)

## fix

Use for existing behaviour that is wrong.

- The handoff must say what happens now and what should happen instead. (judgment)
- The engineer must add a regression test that fails without the fix. (judgment)

## codemod

Use to add an automated code transformation.

- The handoff must create or modify a file under `codemods/`. (checked by validate-handoff)
- The engineer must write an ast-grep rule and a test for the rule. (judgment)

## migration

Use to move the codebase from an old pattern to a new one.

- The lead must count the matches first and put the count in the handoff. (judgment)
- Over 5 matches, the lead must split the work in this order (judgment):
  1. One PR adds the codemod and its tests.
  2. One PR per module applies the codemod.
  3. One PR changes what the codemod couldn't.
  4. A last PR does the removal. Its done checks must prove the old pattern is gone.
- The engineer must do only the step their handoff names. (judgment)

## tests

Use to add tests for behaviour that already exists.

- The handoff must point to the spec the tests come from. (judgment)
- The engineer must write the tests from the spec, not from the code. (judgment)

## rewrite

Use to replace an implementation while keeping its behaviour.

- The handoff must name the old implementation and the behaviour that must not change. (judgment)
- The engineer must run a differential test of old against new before removing the old one. (judgment)

## cleanup

Use to delete dead code, files or dependencies.

- The handoff must name what to remove and how to tell it is unused. (judgment)
- The engineer must remove only what is unused, and report anything that turns out to be in use. (judgment)
