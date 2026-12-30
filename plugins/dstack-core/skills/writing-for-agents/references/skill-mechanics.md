# Skill mechanics

- Model-invoked skills (default): omit `disable-model-invocation` and write a trigger-rich `description`. Pays permanent per-turn context load so agents and peer skills discover it automatically (and can share one reference home).
- User-invoked skills (`disable-model-invocation: true`): write a concise one-line human summary without trigger lists. Pays zero context load; only a human typing the skill name can invoke it (peer skills cannot dispatch it, so shared references between user-only skills belong in plain repo files).
- Routers: when user-invoked skills outgrow human recall, group them in one router that names each `/skill:<slug> (user only)` and when the user should invoke it.
