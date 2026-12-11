# Instructions for agents

This repository holds experiments with
[A2UI](https://github.com/a2ui-project/a2ui): small apps that try the A2UI
SDKs, and write-ups of what the experiments found.

## Skills

Before you start a task that one of these skills covers, read the skill's
`SKILL.md` in full and follow it.

1. [coding](.agent/skills/coding/SKILL.md) is for building or changing an app
   under [simple_chat/apps](simple_chat/apps) and for adding shared components.
   It also holds the repository's standards for code and Markdown, and says
   where videos and screenshots are stored.
2. [record-app-video](.agent/skills/record-app-video/SKILL.md) is for recording
   a phone-size video of an app under [simple_chat/apps](simple_chat/apps),
   publishing it, and linking it in the app's README.
3. [github](.agent/skills/github/SKILL.md) is for authoring and reviewing pull
   requests on GitHub. It works through the dashboard that its
   [requirements.md](.agent/skills/github/requirements.md) describes.
4. [run-simple-chat-experiment](ci/skills/run-simple-chat-experiment/SKILL.md)
   is for running one round of the
   [simple chat experiment](ci/blueprints/experiment.md): it builds the app for
   React, Flutter and Jaspr, records a video of each, and writes up the
   findings in [ci/experiments](ci/experiments).

Skills live in [.agent/skills](.agent/skills), except for the experiment skill,
which is in [ci/skills](ci/skills) next to the blueprints it runs.

When you add, rename or remove a skill, update this list.
