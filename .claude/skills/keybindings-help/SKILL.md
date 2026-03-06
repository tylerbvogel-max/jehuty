---
name: keybindings-help
description: Customize keyboard shortcuts and keybindings
---

# Keybindings Help Skill

## When to Use This Skill
Apply this knowledge when the user wants to:
- Customize keyboard shortcuts in Claude Code or Jehuty
- Rebind keys or add new key combinations
- Create chord bindings (multi-key sequences)
- Modify `~/.claude/keybindings.json`
- Resolve keybinding conflicts

## Key Capabilities
- **Keybinding Configuration**: JSON format for `~/.claude/keybindings.json`
- **Chord Shortcuts**: Multi-key sequences (e.g., Ctrl+K then Ctrl+S)
- **Conflict Resolution**: Identifying and resolving overlapping bindings
- **Platform-Specific Keys**: Mapping between Mac (Cmd) and Linux/Windows (Ctrl)

## Configuration Format
Keybindings are defined in `~/.claude/keybindings.json` as an array of objects:
```json
[
  {
    "key": "ctrl+shift+p",
    "command": "command_palette",
    "when": "editorFocus"
  },
  {
    "key": "ctrl+k ctrl+s",
    "command": "save_all",
    "when": "always"
  }
]
```

## Best Practices
- Back up existing keybindings before making changes
- Use chord bindings (Ctrl+K prefix) for less-common commands
- Avoid overriding critical system shortcuts (Ctrl+C, Ctrl+V)
- Test bindings after changes to verify they work as expected
