---
name: git-operations
description: Git workflows, commits, branches, PRs, and conflict resolution
---

# Git Operations Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Creating commits, branches, or tags
- Pushing, pulling, or syncing with remote repositories
- Creating or reviewing pull requests
- Resolving merge conflicts
- Managing git history (rebase, cherry-pick, bisect)
- Configuring git hooks or workflows

## Key Capabilities
- **Commit Workflow**: Atomic commits, conventional commit messages, staged changes
- **Branch Management**: Feature branches, branch naming conventions, cleanup
- **Pull Requests**: Creating PRs with `gh`, reviewing, merging strategies
- **Conflict Resolution**: Identifying conflicts, merge vs rebase strategies
- **History Management**: Interactive rebase, cherry-pick, bisect for bug hunting
- **Hooks**: Pre-commit, pre-push, commit-msg hooks

## Best Practices
- Write commit messages that explain *why*, not just *what*
- Keep commits atomic — one logical change per commit
- Use `git add <specific files>` over `git add -A` to avoid committing secrets
- Never force-push to main/master without explicit approval
- Always create new commits rather than amending unless explicitly asked
- Use conventional commit prefixes: feat, fix, refactor, docs, test, chore
- Include `Co-Authored-By` trailer when AI-assisted

## Common Workflows

### Feature Branch
```bash
git checkout -b feature/description
# ... make changes ...
git add specific-files
git commit -m "feat: description of change"
git push -u origin feature/description
gh pr create --title "Feature: description" --body "..."
```

### Conflict Resolution
```bash
git fetch origin
git rebase origin/main
# Fix conflicts in editor
git add resolved-files
git rebase --continue
```

### Safe History Cleanup
```bash
git log --oneline -10  # Review recent history
git rebase -i HEAD~3   # Interactive rebase last 3 commits
```
