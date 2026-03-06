// Shared skill definitions — imported by Dashboard, SkillView, and other components

export interface SkillInfo {
  label: string;
  color: string;
  description: string;
  triggers?: string[];
  examples?: string[];
  relatedRoles?: string[];
}

export const SKILL_INFO: Record<string, SkillInfo> = {
  'keybindings-help': {
    label: 'Keybindings Help',
    color: '#f59e0b',
    description: 'Use when the user wants to customize keyboard shortcuts, rebind keys, add chord bindings, or modify ~/.claude/keybindings.json.',
    examples: [
      'rebind ctrl+s',
      'add a chord shortcut',
      'change the submit key',
      'customize keybindings',
    ],
    relatedRoles: ['cto', 'engineer'],
  },
  'claude-developer-platform': {
    label: 'Claude Developer Platform',
    color: '#a78bfa',
    description: 'Build applications that call the Claude API or Anthropic SDK. Use ONLY when the code actually uses or will use the `anthropic` SDK package or Claude API endpoints.',
    triggers: [
      'Code imports `anthropic` or `@anthropic-ai/sdk` (the Anthropic SDK)',
      'Code imports `claude_agent_sdk` or `@anthropic-ai/claude-agent-sdk` (the Agent SDK)',
      'User explicitly asks to use Claude, the Anthropic API, or Anthropic SDK',
      'User needs an AI/LLM and no other provider\'s SDK is already in use',
    ],
    examples: [
      'Build a chatbot using Claude API',
      'Implement streaming responses with Anthropic SDK',
      'Add tool use to a Claude integration',
    ],
    relatedRoles: ['ceo', 'cto', 'pm', 'engineer', 'critic', 'researcher', 'dispatcher'],
  },
  'agent-resources': {
    label: 'Agent Resources',
    color: '#4ade80',
    description: 'Ender lifecycle management, resource allocation, and system health monitoring. Handles spawning, monitoring, and archival of Enders.',
    examples: [
      'Check system health',
      'Monitor active Enders',
      'Allocate resources to roles',
    ],
    relatedRoles: ['agent-resources'],
  },
  'ceo': {
    label: 'CEO',
    color: '#ef4444',
    description: 'Set vision, make final decisions, allocate resources, and evaluate progress. The CEO is the ultimate decision-maker who breaks ties and clarifies direction.',
    examples: [
      'Define project vision',
      'Prioritize features',
      'Make go/no-go decisions',
      'Allocate team resources',
    ],
    relatedRoles: ['ceo'],
  },
  'critic': {
    label: 'Critic',
    color: '#6366f1',
    description: 'Code review, challenging assumptions, and providing constructive criticism. The Critic ensures quality by questioning decisions and identifying weaknesses.',
    examples: [
      'Review pull requests',
      'Challenge architectural decisions',
      'Identify potential bugs',
      'Suggest improvements',
    ],
    relatedRoles: ['critic'],
  },
  'cto': {
    label: 'CTO',
    color: '#3b82f6',
    description: 'Technical architecture, tool selection, code quality standards, and scalability planning. The CTO owns the technical vision and ensures the codebase is maintainable.',
    examples: [
      'Design system architecture',
      'Select technology stack',
      'Set coding standards',
      'Plan for scalability',
    ],
    relatedRoles: ['cto'],
  },
  'designer': {
    label: 'Designer',
    color: '#ec4899',
    description: 'UI/UX design, user flows, branding, and visual design. The Designer ensures the product is intuitive and visually appealing.',
    examples: [
      'Design user interfaces',
      'Create user flows',
      'Develop brand guidelines',
      'Prototype interactions',
    ],
    relatedRoles: ['designer'],
  },
  'dispatcher': {
    label: 'Dispatcher',
    color: '#14b8a6',
    description: 'Central hub for user interaction, task routing, and system coordination. The Dispatcher routes requests to the appropriate Enders.',
    examples: [
      'Route user requests',
      'Coordinate between Enders',
      'Manage task queues',
    ],
    relatedRoles: ['dispatcher'],
  },
  'engineer': {
    label: 'Engineer',
    color: '#10b981',
    description: 'Write clean, tested code that solves the problem. Engineers implement features, fix bugs, and ensure code quality through testing.',
    examples: [
      'Implement new features',
      'Fix bugs',
      'Write unit tests',
      'Refactor code',
    ],
    relatedRoles: ['engineer'],
  },
  'growth': {
    label: 'Growth',
    color: '#f97316',
    description: 'Marketing, user acquisition, content creation, and growth strategy. Growth focuses on expanding the user base and increasing engagement.',
    examples: [
      'Plan marketing campaigns',
      'Analyze user acquisition',
      'Create content strategy',
      'Optimize conversion funnels',
    ],
    relatedRoles: ['growth'],
  },
  'ops-finance': {
    label: 'Ops & Finance',
    color: '#8b5cf6',
    description: 'Budget management, compliance, operations, and finance. Ops/Finance ensures the business runs smoothly and stays financially healthy.',
    examples: [
      'Manage budgets',
      'Track expenses',
      'Ensure compliance',
      'Plan operations',
    ],
    relatedRoles: ['ops-finance'],
  },
  'orchestrator': {
    label: 'Orchestrator',
    color: '#06b6d4',
    description: 'Coordination, tracking progress, and resolving conflicts. The Orchestrator ensures all Enders work together effectively.',
    examples: [
      'Coordinate team efforts',
      'Track project progress',
      'Resolve conflicts',
      'Facilitate communication',
    ],
    relatedRoles: ['orchestrator'],
  },
  'pm': {
    label: 'Product Manager',
    color: '#fbbf24',
    description: 'Features, specs, user stories, prioritization, and roadmap planning. The PM defines what to build and ensures it meets user needs.',
    examples: [
      'Write user stories',
      'Prioritize backlog',
      'Define product roadmap',
      'Gather requirements',
    ],
    relatedRoles: ['pm'],
  },
  'qa': {
    label: 'QA',
    color: '#e11d48',
    description: 'Testing, quality assurance, finding bugs, and ensuring reliability. QA ensures the product works correctly before release.',
    examples: [
      'Write test cases',
      'Perform regression testing',
      'Find and report bugs',
      'Verify fixes',
    ],
    relatedRoles: ['qa'],
  },
  'researcher': {
    label: 'Researcher',
    color: '#a855f7',
    description: 'Market research, competitor analysis, and trend identification. The Researcher gathers insights to inform product and business decisions.',
    examples: [
      'Analyze competitors',
      'Research market trends',
      'Conduct user research',
      'Synthesize findings',
    ],
    relatedRoles: ['researcher'],
  },
  'sales': {
    label: 'Sales',
    color: '#84cc16',
    description: 'Sales, leads, demos, and customer outreach. Sales focuses on acquiring and retaining customers.',
    examples: [
      'Conduct demos',
      'Manage leads',
      'Close deals',
      'Build customer relationships',
    ],
    relatedRoles: ['sales'],
  },

  'far-contract-law': {
    label: 'FAR Contract Law',
    color: '#1d4ed8',
    description: 'FAR legal foundation — contract types, risk allocation, cost principles, disputes, termination, changes doctrine, and legal interpretation for aerospace manufacturers.',
    examples: [
      'Interpret contract type risk allocation (FFP vs. CPFF vs. T&M)',
      'Assess constructive change claims',
      'Evaluate termination for convenience settlement rights',
      'Analyze solicitation for legal risk and ambiguity',
      'Determine allowable vs. unallowable costs under FAR Part 31',
    ],
    relatedRoles: ['sales', 'growth', 'ops-finance'],
  },

  // Cross-cutting capability skills
  'git-operations': {
    label: 'Git Operations',
    color: '#f97316',
    description: 'Git workflows, commits, branches, PRs, and conflict resolution. Handles version control operations and repository management.',
    examples: [
      'Commit and push changes',
      'Create feature branches',
      'Resolve merge conflicts',
      'Create pull requests',
    ],
    relatedRoles: ['engineer', 'cto', 'qa'],
  },
  'testing': {
    label: 'Testing',
    color: '#06d6a0',
    description: 'Write and run tests (pytest, jest), coverage analysis, and test strategy design.',
    examples: [
      'Write unit tests',
      'Run test suites',
      'Analyze coverage gaps',
      'Design test strategies',
    ],
    relatedRoles: ['qa', 'engineer', 'cto'],
  },
  'debugging': {
    label: 'Debugging',
    color: '#ff6b6b',
    description: 'Error diagnosis, stack trace analysis, logging strategies, and bug isolation.',
    examples: [
      'Analyze stack traces',
      'Diagnose runtime errors',
      'Add structured logging',
      'Isolate flaky behavior',
    ],
    relatedRoles: ['engineer', 'cto', 'qa'],
  },
  'performance': {
    label: 'Performance',
    color: '#ffd166',
    description: 'Profiling, optimization, caching strategies, and bundle analysis.',
    examples: [
      'Profile slow endpoints',
      'Optimize database queries',
      'Implement caching',
      'Reduce bundle size',
    ],
    relatedRoles: ['engineer', 'cto'],
  },
  'database': {
    label: 'Database',
    color: '#118ab2',
    description: 'SQLAlchemy patterns, Alembic migrations, query optimization, and schema design.',
    examples: [
      'Design database schema',
      'Create Alembic migrations',
      'Optimize queries',
      'Add indexes',
    ],
    relatedRoles: ['engineer', 'cto'],
  },
  'deployment': {
    label: 'Deployment',
    color: '#073b4c',
    description: 'Build pipelines, serving, restarting services, health checks, and monitoring.',
    examples: [
      'Build and serve the app',
      'Restart backend service',
      'Run health checks',
      'Troubleshoot port conflicts',
    ],
    relatedRoles: ['engineer', 'cto', 'ops-finance'],
  },
  'documentation': {
    label: 'Documentation',
    color: '#83c5be',
    description: 'ADRs, API docs, code comments, README updates, and session handoffs.',
    examples: [
      'Write architecture decision records',
      'Document API endpoints',
      'Update CLAUDE.md',
      'Write session handoffs',
    ],
    relatedRoles: ['pm', 'cto', 'engineer'],
  },
  'security': {
    label: 'Security',
    color: '#e63946',
    description: 'Input validation, auth patterns, secrets management, and vulnerability checks.',
    examples: [
      'Validate API inputs',
      'Audit for secrets in code',
      'Review file upload safety',
      'Run dependency audits',
    ],
    relatedRoles: ['engineer', 'cto', 'critic'],
  },
};

// Short labels for compact displays (hexagon badges, etc.)
export const SKILL_SHORT_LABELS: Record<string, string> = {
  'keybindings-help': 'Keys',
  'claude-developer-platform': 'Claude',
  'agent-resources': 'Resources',
  'ceo': 'CEO',
  'critic': 'Critic',
  'cto': 'CTO',
  'designer': 'Design',
  'dispatcher': 'Dispatch',
  'engineer': 'Eng',
  'growth': 'Growth',
  'ops-finance': 'Ops',
  'orchestrator': 'Orch',
  'pm': 'PM',
  'qa': 'QA',
  'researcher': 'Research',
  'sales': 'Sales',
  'far-contract-law': 'FAR Law',
  'git-operations': 'Git',
  'testing': 'Test',
  'debugging': 'Debug',
  'performance': 'Perf',
  'database': 'DB',
  'deployment': 'Deploy',
  'documentation': 'Docs',
  'security': 'Sec',
};
