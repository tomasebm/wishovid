# Planner: Qwen4 35B-A3B (fits the PC) vs Claude Opus 5.5 (baseline)

Brief: `briefs/lighthouse.md`, 6 shots. Both plans validated on the first try. Claude ran through Claude Code's headless mode (Claude plan, no API key).

| | Qwen4 35B-A3B | Claude Opus 5.5 |
|---|---|---|
| Time | ~11 s | ~23 s |
| Look vs clothing kept apart | No: Maren's look repeats her clothes | Yes |
| One action per shot | No: shots chain 3–5 actions, too many for one still | Yes |
| Framing matches camera text | No: shot 6 is "medium" but says "static wide" | Yes |
| Characters per shot accurate | No: shot 1 (close-up on kelp) lists both | Yes: shot 5 is only the robot |
| Locations | 4 | 3 |

**Takeaway:** both are usable; Claude's shots are easier to turn into single stills. Qwen's main fault is cramming several actions into one shot, which a prompt rule may fix.
