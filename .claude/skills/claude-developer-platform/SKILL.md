---
name: claude-developer-platform
description: Build applications using the Claude API or Anthropic SDK
---

# Claude Developer Platform Skill

## When to Use This Skill
Apply this knowledge when:
- Code imports `anthropic` or `@anthropic-ai/sdk` (the Anthropic SDK)
- Code imports `claude_agent_sdk` or `@anthropic-ai/claude-agent-sdk` (the Agent SDK)
- User explicitly asks to use Claude, the Anthropic API, or Anthropic SDK
- User needs an AI/LLM integration and no other provider's SDK is already in use
- Building chatbots, AI assistants, or LLM-powered features

## Key Capabilities
- **Anthropic SDK**: Client initialization, message creation, streaming responses
- **Tool Use / Function Calling**: Define tools, handle tool_use blocks, return tool_result
- **Streaming**: Server-sent events, chunk handling, real-time response display
- **Multi-turn Conversations**: Message history management, system prompts, context windows
- **Prompt Engineering**: System prompt design, few-shot examples, output formatting
- **Extended Thinking**: Enable and consume thinking blocks for complex reasoning
- **Prompt Caching**: Cache system prompts and long contexts for cost savings

## Best Practices
- Always use the latest SDK version conventions
- Prefer streaming for user-facing interactions
- Handle rate limits and errors gracefully (retry with exponential backoff)
- Use system prompts for consistent behavior across turns
- Keep conversation context within model limits (200K tokens for most models)
- Use prompt caching for repeated system prompts to reduce latency and cost

## Model Selection Guidance
- **Opus 4.6** ($5/$25 per 1M): Complex reasoning, code generation, architecture decisions
- **Sonnet 4.6** ($3/$15 per 1M): Fast balanced performance, most tasks
- **Haiku 4.5** ($1/$5 per 1M): Quick classification, summarization, cost-sensitive tasks
