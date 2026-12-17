---
title: Overview
---

A Lighthouse app is a program with a manifest. It connects to Lighthouse, offers tools to agents, messages them, and adds
what it knows to their context. An app can run in two ways:

- **Standalone:** a program you start yourself, such as a script, a desktop app or a program on another machine. It
  uses Lighthouse's agents, with the context of everything else the user does in Lighthouse, without running agents or
  managing their context itself. [Standalone apps with Lighthouse agents](standalone-apps.md) is the main guide: setting
  an app up, working with agents, and everything an app specifies.
- **Inside Lighthouse:** installed in Lighthouse, the same program becomes the app's backend, which Lighthouse starts and keeps
  running, and the app can show a panel beside the agents' conversations. [Apps inside Lighthouse](inside-lighthouse.md) covers
  only what changes, so read the main guide first.

Some apps play a special part: [context sources](context-sources.md) add to agents' context before each model call,
and [executors](executors.md) run agents' commands and file tools. Any app can also add commands, menu items and
badges to Lighthouse's own screen: see [UI extensions](ui-extensions.md).

## What an app is

An app has up to three parts:

| Part | What it is | When it is needed |
|---|---|---|
| The manifest, `app.toml` | What the app is, what it gives agents, and what it may do. | Always. |
| The program | The app's code, in Python or TypeScript. A standalone app's program is one you run. Inside Lighthouse, it is the app's backend, which Lighthouse runs. | For anything that runs on the computer, such as its tools. An app whose panel answers all its tools needs none. |
| The panel | A web page that Lighthouse shows in a task. See [Apps inside Lighthouse: the panel](inside-lighthouse.md#the-panel). | For anything the user sees in Lighthouse. |

The program and the panel use the same `lighthouse` object. Lighthouse's app interface defines it once, as data: every call,
the wire format, the manifest's format and the capability rules, with test vectors for them.
[The app protocol](app-protocol.md) is its specification. The libraries:

- **Python:** `lighthouse_app`, which with `lighthouse_interface` makes up the Python SDK. It is installed with Lighthouse. To
  install it on its own from a checkout of Lighthouse, run `pip install lighthouse/sdk`. Your program imports only
  `lighthouse_app`.
- **TypeScript:** `@lighthouse/app`, built on `@lighthouse/protocol`. For now it is a package in Lighthouse's own workspace, so
  your program builds against a checkout of Lighthouse.
- **The panel:** the panel kit, which Lighthouse serves to every panel. See
  [The panel library](inside-lighthouse.md#the-panel-library).

### Python and TypeScript

The two SDKs have the same calls and handlers, and differ only as their languages do:

| | Python | TypeScript |
|---|---|---|
| Names | `snake_case`: `agents.on_attached`, `docs.clear_zone` | `camelCase`: `agents.onAttached`, `docs.clearZone` |
| Handlers | Decorators, such as `@lighthouse.tools.handle("add")`, or plain calls | Calls: `lighthouse.tools.handle("add", fn)` |
| Calls | Return their answer. Each handler runs in a thread of its own. | Return a promise. Handlers may be async. |
| Optional parameters | Keywords: `channel=channel` | One object after the required parameters: `{ channel }` |
| Refusals | Raised | Rejected |

Each example in these pages has a tab for each language, and the docs remember the one you pick. Calls and handlers
are named in their Python form, except the panel's, which are in camelCase since the panel is a web page.
