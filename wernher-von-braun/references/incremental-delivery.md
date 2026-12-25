# Incremental delivery

Build a usable version of the agreed features first, then deepen them and add more. Do not build the finished version of one component at a time.

## The first milestone

- Every feature the owner agreed for the first version works end to end, together, for the real user. Simplify depth, never scope: a feature may be plain, slow or manual behind the scenes, but it does its job. Dropping or stubbing one needs the owner's decision, and the plan says so.
- The plan says what the milestone does for each agreed feature.
- Include the safeguards that make the first release safe for real users, judged from the actual risks, constraints and agreed requirements: for example who may see or change data, where secrets live, protection against loss, safe handling of irreversible actions and a test of the main flow, where they apply. Give each an acceptance criterion. Defer optional hardening, such as scale and polish, until evidence warrants it.
- Every milestone is usable on its own.

## After it

Plan the evolution of agreed features and any new features, prioritised by the owner's goals, the value added and the evidence so far. Keep new features proposals until the owner agrees them. After each milestone, reorder by what was learned about use, failures, feedback and surprises. Removing an agreed feature or an exclusion is the owner's decision.
