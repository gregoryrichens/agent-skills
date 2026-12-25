# Incremental delivery

When designing build plans for applications or features, you will use an incremental approach.

The goal is to build the minimum viable version of a feature first, and then add robustness (security, auth, clean code, edge cases, scale considerations) and new features. Features should be added in order of priority. A helpful analogy is first to build a walking skeleton, and then add muscle, sinew, organs, etc. which enable the "being" to perform functions other than walking (running, talking, etc.).

The goal is NOT to build an application by subdividing it into component pieces and building the advanced, final versions of each piece one at a time.

Each milestone in a build plan must be something a user can use on its own.

The first milestone includes a working version of every feature the owner agreed for the first release, with the safeguards needed to make it safe to put in front of real users. Leave the rest of the robustness work for later. After each milestone, use what you learn to reprioritise the improvements and new features that remain.
