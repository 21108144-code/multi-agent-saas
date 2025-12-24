import { AgentInterface } from '@/components/agents/agent-interface';

export default function AgentsPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-slate-900 mb-2">AI Agents</h1>
      <p className="text-slate-600 mb-8">
        Select an agent and enter your query to get started.
      </p>
      <AgentInterface />
    </div>
  );
}
