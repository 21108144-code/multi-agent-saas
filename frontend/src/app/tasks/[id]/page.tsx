'use client';

import { useAuth } from '@/lib/auth-context';
import { useRouter, useParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { tasksApi } from '@/lib/api';
import { 
  Search, 
  ListChecks, 
  Target, 
  Code, 
  ArrowLeft,
  Clock,
  CheckCircle2,
  AlertCircle,
  Calendar,
  Copy,
  Check
} from 'lucide-react';

// Import result components
import { ResearchResult } from '@/components/agents/results/research-result';
import { PlanningResult } from '@/components/agents/results/planning-result';
import { DecisionResult } from '@/components/agents/results/decision-result';
import { CodingResult } from '@/components/agents/results/coding-result';

interface Task {
  id: string;
  agent_type: string;
  status: string;
  input_data: {
    query?: string;
    context?: string;
    options?: Record<string, unknown>;
  };
  output_data?: Record<string, unknown>;
  error_message?: string;
  created_at: string;
  completed_at?: string;
}

const agentConfig: Record<string, { name: string; icon: typeof Search; color: string }> = {
  research: { name: 'Research Agent', icon: Search, color: 'from-blue-500 to-cyan-500' },
  planning: { name: 'Planning Agent', icon: ListChecks, color: 'from-purple-500 to-pink-500' },
  decision: { name: 'Decision Agent', icon: Target, color: 'from-orange-500 to-red-500' },
  coding: { name: 'Coding Agent', icon: Code, color: 'from-green-500 to-emerald-500' },
};

export default function TaskDetailPage() {
  const { isLoading, isAuthenticated } = useAuth();
  const router = useRouter();
  const params = useParams();
  const taskId = params.id as string;
  
  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  useEffect(() => {
    if (taskId && isAuthenticated) {
      fetchTask();
    }
  }, [taskId, isAuthenticated]);

  const fetchTask = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await tasksApi.get(taskId);
      setTask(response.data);
    } catch (err) {
      console.error('Failed to fetch task:', err);
      setError('Task not found or you do not have permission to view it.');
    } finally {
      setLoading(false);
    }
  };

  const copyQuery = () => {
    if (task?.input_data?.query) {
      navigator.clipboard.writeText(task.input_data.query);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const renderResult = () => {
    if (!task?.output_data) {
      return <p className="text-gray-500">No output data available</p>;
    }

    // output_data contains the result directly (not nested under 'result')
    const resultData = task.output_data;
    
    // Debug: log the data
    console.log('Task output_data:', resultData);
    console.log('Agent type:', task.agent_type);

    try {
      switch (task.agent_type) {
        case 'research':
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          return <ResearchResult data={resultData as any} />;
        case 'planning':
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          return <PlanningResult data={resultData as any} />;
        case 'decision':
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          return <DecisionResult data={resultData as any} />;
        case 'coding':
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          return <CodingResult data={resultData as any} />;
        default:
          return (
            <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
              {JSON.stringify(resultData, null, 2)}
            </pre>
          );
      }
    } catch (error) {
      console.error('Error rendering result:', error);
      return (
        <div>
          <p className="text-red-500 mb-2">Error rendering result</p>
          <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
            {JSON.stringify(resultData, null, 2)}
          </pre>
        </div>
      );
    }
  };

  if (isLoading || loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!isAuthenticated) return null;

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 py-8">
        <div className="max-w-4xl mx-auto px-4">
          <Link 
            href="/dashboard" 
            className="inline-flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Dashboard
          </Link>
          <div className="bg-white rounded-xl shadow-md p-8 text-center">
            <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
            <h1 className="text-2xl font-bold text-gray-900 mb-2">Error</h1>
            <p className="text-gray-600">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  if (!task) return null;

  const config = agentConfig[task.agent_type] || agentConfig.research;
  const Icon = config.icon;

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 py-8">
      <div className="max-w-4xl mx-auto px-4">
        {/* Back Button */}
        <Link 
          href="/dashboard" 
          className="inline-flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Dashboard
        </Link>

        {/* Header */}
        <div className="bg-white rounded-xl shadow-md overflow-hidden mb-6">
          <div className={`h-2 bg-gradient-to-r ${config.color}`}></div>
          <div className="p-6">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-4">
                <div className={`p-3 rounded-lg bg-gradient-to-br ${config.color} bg-opacity-10`}>
                  <Icon className="w-8 h-8 text-gray-700" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">{config.name}</h1>
                  <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-4 h-4" />
                      {new Date(task.created_at).toLocaleString()}
                    </span>
                    <span className={`inline-flex px-2 py-1 rounded-full text-xs font-medium ${
                      task.status === 'completed' ? 'bg-green-100 text-green-800' :
                      task.status === 'failed' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {task.status === 'completed' ? (
                        <CheckCircle2 className="w-3 h-3 mr-1" />
                      ) : task.status === 'failed' ? (
                        <AlertCircle className="w-3 h-3 mr-1" />
                      ) : (
                        <Clock className="w-3 h-3 mr-1" />
                      )}
                      {task.status}
                    </span>
                  </div>
                </div>
              </div>
              <Link
                href="/agents"
                className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-4 py-2 rounded-lg font-medium hover:from-blue-700 hover:to-purple-700 transition-all text-sm"
              >
                New Task
              </Link>
            </div>
          </div>
        </div>

        {/* Query */}
        <div className="bg-white rounded-xl shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold text-gray-900">Query</h2>
            <button
              onClick={copyQuery}
              className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
            >
              {copied ? (
                <>
                  <Check className="w-4 h-4 text-green-500" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4" />
                  Copy
                </>
              )}
            </button>
          </div>
          <p className="text-gray-700 bg-gray-50 p-4 rounded-lg">
            {task.input_data?.query || 'No query provided'}
          </p>
        </div>

        {/* Result */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Result</h2>
          {task.status === 'completed' && task.output_data ? (
            <div>
              {renderResult()}
            </div>
          ) : task.status === 'failed' ? (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-700">{task.error_message || 'Task failed'}</p>
            </div>
          ) : (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p className="text-yellow-700">Task is still processing...</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
