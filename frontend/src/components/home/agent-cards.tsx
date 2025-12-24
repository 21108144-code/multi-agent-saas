import Link from 'next/link';
import { Search, Calendar, Scale, Code } from 'lucide-react';

const agents = [
  {
    name: 'Research Agent',
    description: 'Analyze documents, search the web, and synthesize information from multiple sources.',
    icon: Search,
    href: '/agents/research',
    color: 'bg-blue-500',
    features: ['Web Search', 'Wikipedia', 'PDF Analysis', 'Summarization'],
  },
  {
    name: 'Planning Agent',
    description: 'Create project plans, checklists, schedules, and break down complex tasks.',
    icon: Calendar,
    href: '/agents/planning',
    color: 'bg-green-500',
    features: ['Task Breakdown', 'Scheduling', 'Milestones', 'Risk Analysis'],
  },
  {
    name: 'Decision Agent',
    description: 'Compare options, analyze trade-offs, and get data-driven recommendations.',
    icon: Scale,
    href: '/agents/decision',
    color: 'bg-purple-500',
    features: ['Pros/Cons', 'Scoring', 'Recommendations', 'Risk Assessment'],
  },
  {
    name: 'Coding Agent',
    description: 'Generate production-ready code, tests, and documentation in multiple languages.',
    icon: Code,
    href: '/agents/coding',
    color: 'bg-orange-500',
    features: ['Code Generation', 'Unit Tests', 'Documentation', 'Best Practices'],
  },
];

export function AgentCards() {
  return (
    <section>
      <h2 className="text-3xl font-bold text-slate-900 text-center mb-4">
        Specialized AI Agents
      </h2>
      <p className="text-slate-600 text-center mb-12 max-w-2xl mx-auto">
        Each agent is optimized for specific tasks, working together to help you accomplish complex goals.
      </p>
      
      <div className="grid md:grid-cols-2 gap-6">
        {agents.map((agent) => (
          <Link
            key={agent.name}
            href={agent.href}
            className="card group hover:border-primary-300 transition-all"
          >
            <div className="flex items-start gap-4">
              <div className={`${agent.color} p-3 rounded-xl text-white`}>
                <agent.icon className="h-6 w-6" />
              </div>
              <div className="flex-1">
                <h3 className="text-xl font-semibold text-slate-900 group-hover:text-primary-600 transition-colors">
                  {agent.name}
                </h3>
                <p className="text-slate-600 mt-2 mb-4">
                  {agent.description}
                </p>
                <div className="flex flex-wrap gap-2">
                  {agent.features.map((feature) => (
                    <span
                      key={feature}
                      className="text-xs bg-slate-100 text-slate-600 px-2 py-1 rounded-full"
                    >
                      {feature}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
