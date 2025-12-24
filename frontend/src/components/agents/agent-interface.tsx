'use client';

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Search, Calendar, Scale, Code, Send, Loader2 } from 'lucide-react';
import { agentsApi } from '@/lib/api';
import { ResearchResult } from './results/research-result';
import { PlanningResult } from './results/planning-result';
import { DecisionResult } from './results/decision-result';
import { CodingResult } from './results/coding-result';

type AgentType = 'research' | 'planning' | 'decision' | 'coding';

const agentConfig = {
  research: {
    name: 'Research Agent',
    icon: Search,
    color: 'bg-blue-500',
    description: 'Analyze documents, search the web, and synthesize information.',
    placeholder: 'e.g., "What are the latest trends in AI development?"',
  },
  planning: {
    name: 'Planning Agent',
    icon: Calendar,
    color: 'bg-green-500',
    description: 'Create project plans, checklists, and schedules.',
    placeholder: 'e.g., "Create a plan for building a mobile app in 3 months"',
  },
  decision: {
    name: 'Decision Agent',
    icon: Scale,
    color: 'bg-purple-500',
    description: 'Compare options and get data-driven recommendations.',
    placeholder: 'e.g., "Should I use React or Vue for my next project?"',
  },
  coding: {
    name: 'Coding Agent',
    icon: Code,
    color: 'bg-orange-500',
    description: 'Generate production-ready code and tests.',
    placeholder: 'e.g., "Write a Python function to parse CSV files"',
  },
};

export function AgentInterface() {
  const [selectedAgent, setSelectedAgent] = useState<AgentType>('research');
  const [query, setQuery] = useState('');
  const [result, setResult] = useState<any>(null);

  const mutation = useMutation({
    mutationFn: async ({ agent, query }: { agent: AgentType; query: string }) => {
      const response = await agentsApi[agent](query);
      return response.data;
    },
    onSuccess: (data) => {
      setResult(data);
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setResult(null);
    mutation.mutate({ agent: selectedAgent, query });
  };

  const config = agentConfig[selectedAgent];
  const AgentIcon = config.icon;

  return (
    <div className="space-y-6">
      {/* Agent Selection */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {(Object.keys(agentConfig) as AgentType[]).map((agent) => {
          const cfg = agentConfig[agent];
          const Icon = cfg.icon;
          const isSelected = selectedAgent === agent;
          
          return (
            <button
              key={agent}
              onClick={() => {
                setSelectedAgent(agent);
                setResult(null);
              }}
              className={`p-4 rounded-xl border-2 transition-all ${
                isSelected
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-slate-200 hover:border-slate-300'
              }`}
            >
              <div className={`${cfg.color} w-10 h-10 rounded-lg flex items-center justify-center text-white mb-2 mx-auto`}>
                <Icon className="h-5 w-5" />
              </div>
              <div className="font-medium text-slate-900 text-sm">{cfg.name}</div>
            </button>
          );
        })}
      </div>

      {/* Selected Agent Info */}
      <div className="card">
        <div className="flex items-center gap-3 mb-4">
          <div className={`${config.color} p-3 rounded-xl text-white`}>
            <AgentIcon className="h-6 w-6" />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-slate-900">{config.name}</h2>
            <p className="text-slate-600 text-sm">{config.description}</p>
          </div>
        </div>

        {/* Query Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={config.placeholder}
            rows={4}
            className="input resize-none"
            disabled={mutation.isPending}
          />
          
          <button
            type="submit"
            disabled={mutation.isPending || !query.trim()}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {mutation.isPending ? (
              <>
                <Loader2 className="h-5 w-5 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Send className="h-5 w-5" />
                Run {config.name}
              </>
            )}
          </button>
        </form>
      </div>

      {/* Error Display */}
      {mutation.isError && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700">
          <strong>Error:</strong> {(mutation.error as Error).message}
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="agent-result">
          <div className="agent-result-header">
            <div className={`${config.color} p-2 rounded-lg text-white`}>
              <AgentIcon className="h-5 w-5" />
            </div>
            <h3 className="text-lg font-semibold text-slate-900">{config.name} Results</h3>
          </div>
          
          {selectedAgent === 'research' && <ResearchResult data={result.result} />}
          {selectedAgent === 'planning' && <PlanningResult data={result.result} />}
          {selectedAgent === 'decision' && <DecisionResult data={result.result} />}
          {selectedAgent === 'coding' && <CodingResult data={result.result} />}
        </div>
      )}
    </div>
  );
}
