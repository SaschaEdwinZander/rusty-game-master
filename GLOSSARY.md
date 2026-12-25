# rusty-game-master

Opinionated solo-OSS Rust engineering kit combining reference guidance, reusable starter files, and user-invoked agent workflows.

## Language

**Playbook**:
The reference documentation explaining architectural defaults, CI discipline, solo-OSS maintenance rules, and agent workflows.
_Avoid_: Guidebook, wiki, manual

**Skill**:
A user-invoked workflow package in open `SKILL.md` format that executes a concrete lifecycle task against a target Rust repository.
_Avoid_: Prompt, macro, plugin

**Template**:
A plain-text starter file containing `{{PLACEHOLDER}}` markers copied and adapted into a target repository without an external scaffold engine.
_Avoid_: Boilerplate, stub, archetype

**Core**:
The baseline set of **Template** files applied to every solo-OSS Rust project regardless of project type.
_Avoid_: Base preset, minimal mode

**Opt-Out Module**:
An optional **Template** module enabled by default during bootstrap unless the maintainer explicitly declines it.
_Avoid_: Default add-on, soft requirement

**Opt-In Module**:
An optional **Template** module excluded by default and added only when the target project needs its capability.
_Avoid_: Extra, plugin module

**Guardrail**:
A deterministic automated check enforcing a structural, formatting, policy, or size constraint without relying on manual memory.
_Avoid_: Guideline, best practice, reminder

**Ratchet**:
A **Guardrail** baseline that records current legacy violations as ceilings so they can only shrink and never grow silently.
_Avoid_: Allowlist, ignore list, exception table
