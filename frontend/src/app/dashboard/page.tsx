'use client';

import { useAuth } from '@/lib/auth-context';
import { useRouter } from 'next/navigation';
import { useEffect, useState, useCallback } from 'react';
import Link from 'next/link';
import { tasksApi } from '@/lib/api';
import { 
  Search, 
  ListChecks, 
  Target, 
  Code, 
  TrendingUp, 
  Clock,
  CheckCircle2,
  AlertCircle,
  RefreshCw
} from 'lucide-react';

interface Task {
  id: string;
  agent_type: string;
  status: string;
  input_data: Record<string, unknown>;
  output_data?: Record<string, unknown>;
  created_at: string;
  completed_at?: string;
}

interface TaskStats {
  total: number;
  completed: number;
  in_progress: number;
  failed: number;
}

interface AgentStats {
  [key: string]: { total: number; completed: number };
}

export default function Dashboard() {
  const { user, isLoading, isAuthenticated } = useAuth();
  const router = useRouter();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [stats, setStats] = useState<TaskStats>({ total: 0, completed: 0, in_progress: 0, failed: 0 });
  const [agentStats, setAgentStats] = useState<AgentStats>({
    research: { total: 0, completed: 0 },
    planning: { total: 0, completed: 0 },
    decision: { total: 0, completed: 0 },
    coding: { total: 0, completed: 0 },
  });
  const [loadingTasks, setLoadingTasks] = useState(true);

  // Define fetchTasks first so it can be used in useEffects
  const fetchTasks = useCallback(async () => {
    try {
      setLoadingTasks(true);
      console.log('Dashboard: Calling tasksApi.list...');
      const response = await tasksApi.list({ page: 1, page_size: 100 });
      console.log('Dashboard: Tasks response:', response.data);
      const taskList: Task[] = response.data.tasks || [];
      setTasks(taskList);
      
      // Calculate stats
      const newStats: TaskStats = {
        total: taskList.length,
        completed: taskList.filter(t => t.status === 'completed').length,
        in_progress: taskList.filter(t => t.status === 'pending' || t.status === 'processing').length,
        failed: taskList.filter(t => t.status === 'failed').length,
      };
      setStats(newStats);

      // Calculate per-agent stats
      const newAgentStats: AgentStats = {
        research: { total: 0, completed: 0 },
        planning: { total: 0, completed: 0 },
        decision: { total: 0, completed: 0 },
        coding: { total: 0, completed: 0 },
      };
      taskList.forEach(task => {
        if (newAgentStats[task.agent_type]) {
          newAgentStats[task.agent_type].total++;
          if (task.status === 'completed') {
            newAgentStats[task.agent_type].completed++;
          }
        }
      });
      setAgentStats(newAgentStats);
    } catch (error) {
      console.error('Dashboard: Failed to fetch tasks:', error);
    } finally {
      setLoadingTasks(false);
    }
  }, []);

  // Redirect if not authenticated
  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  // Fetch tasks whenever we land on this page
  useEffect(() => {
    // Check for token directly instead of relying on auth state
    const token = localStorage.getItem('auth_token');
    console.log('Dashboard mount - token exists:', !!token, 'isAuthenticated:', isAuthenticated, 'isLoading:', isLoading);
    if (token) {
      console.log('Dashboard: Token found, fetching tasks...');
      fetchTasks();
    }
  }, []); // Run only on mount

  // Also fetch when auth state becomes authenticated
  useEffect(() => {
    if (isAuthenticated) {
      console.log('Dashboard: isAuthenticated changed to true, fetching tasks...');
      fetchTasks();
    }
  }, [isAuthenticated, fetchTasks]);

  // Show loading only while checking auth (max 2 seconds)
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  // If not authenticated, redirect will happen, show nothing
  if (!isAuthenticated) {
    return null;
  }

  const agents = [
    {
      id: 'research',
      name: 'Research Agent',
      icon: Search,
      description: 'Document analysis & web research',
      color: 'from-blue-500 to-cyan-500',
    },
    {
      id: 'planning',
      name: 'Planning Agent',
      icon: ListChecks,
      description: 'Project planning & task breakdown',
      color: 'from-purple-500 to-pink-500',
    },
    {
      id: 'decision',
      name: 'Decision Agent',
      icon: Target,
      description: 'Multi-criteria decision analysis',
      color: 'from-orange-500 to-red-500',
    },
    {
      id: 'coding',
      name: 'Coding Agent',
      icon: Code,
      description: 'Code generation & debugging',
      color: 'from-green-500 to-emerald-500',
    }
  ];

  const recentTasks = tasks.slice(0, 5);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Welcome back, {user?.email?.split('@')[0] || 'User'}!
              </h1>
              <p className="text-gray-600 mt-1">
                Your AI-powered multi-agent workspace
              </p>
            </div>
            <div className="flex gap-3">
              <button
                onClick={fetchTasks}
                disabled={loadingTasks}
                className="bg-gray-100 text-gray-700 px-4 py-3 rounded-lg font-semibold hover:bg-gray-200 transition-all flex items-center gap-2"
              >
                <RefreshCw className={`w-5 h-5 ${loadingTasks ? 'animate-spin' : ''}`} />
                Refresh
              </button>
              <Link
                href="/agents"
                className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-6 py-3 rounded-lg font-semibold hover:from-blue-700 hover:to-purple-700 transition-all shadow-lg hover:shadow-xl"
              >
                Start New Task
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 font-medium">Total Tasks</p>
                <p className="text-3xl font-bold text-gray-900 mt-2">{stats.total}</p>
              </div>
              <div className="bg-blue-100 rounded-full p-3">
                <TrendingUp className="w-6 h-6 text-blue-600" />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 font-medium">Completed</p>
                <p className="text-3xl font-bold text-green-600 mt-2">{stats.completed}</p>
              </div>
              <div className="bg-green-100 rounded-full p-3">
                <CheckCircle2 className="w-6 h-6 text-green-600" />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 font-medium">In Progress</p>
                <p className="text-3xl font-bold text-yellow-600 mt-2">{stats.in_progress}</p>
              </div>
              <div className="bg-yellow-100 rounded-full p-3">
                <Clock className="w-6 h-6 text-yellow-600" />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 font-medium">Failed</p>
                <p className="text-3xl font-bold text-red-600 mt-2">{stats.failed}</p>
              </div>
              <div className="bg-red-100 rounded-full p-3">
                <AlertCircle className="w-6 h-6 text-red-600" />
              </div>
            </div>
          </div>
        </div>

        {/* Available Agents */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Your AI Agents</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {agents.map((agent) => {
              const Icon = agent.icon;
              const agentStat = agentStats[agent.id] || { total: 0, completed: 0 };
              return (
                <Link
                  key={agent.id}
                  href="/agents"
                  className="group bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden border border-gray-200 hover:border-gray-300"
                >
                  <div className={`h-2 bg-gradient-to-r ${agent.color}`}></div>
                  <div className="p-6">
                    <div className={`inline-flex p-3 rounded-lg bg-gradient-to-br ${agent.color} bg-opacity-10 mb-4`}>
                      <Icon className="w-8 h-8 text-gray-700" />
                    </div>
                    <h3 className="text-lg font-bold text-gray-900 mb-2 group-hover:text-blue-600 transition-colors">
                      {agent.name}
                    </h3>
                    <p className="text-sm text-gray-600 mb-4">
                      {agent.description}
                    </p>
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-gray-500">
                        {agentStat.completed}/{agentStat.total} tasks
                      </span>
                      <span className="text-blue-600 font-medium group-hover:translate-x-1 transition-transform inline-block">
                        Use →
                      </span>
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Recent Activity</h2>
          {loadingTasks ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
              <p className="text-gray-500 mt-4">Loading tasks...</p>
            </div>
          ) : recentTasks.length > 0 ? (
            <div className="space-y-4">
              {recentTasks.map((task) => (
                <Link 
                  key={task.id} 
                  href={`/tasks/${task.id}`}
                  className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer group"
                >
                  <div className="flex items-center gap-4">
                    <div className={`p-2 rounded-lg ${
                      task.status === 'completed' ? 'bg-green-100' :
                      task.status === 'failed' ? 'bg-red-100' : 'bg-yellow-100'
                    }`}>
                      {task.status === 'completed' ? (
                        <CheckCircle2 className="w-5 h-5 text-green-600" />
                      ) : task.status === 'failed' ? (
                        <AlertCircle className="w-5 h-5 text-red-600" />
                      ) : (
                        <Clock className="w-5 h-5 text-yellow-600" />
                      )}
                    </div>
                    <div>
                      <p className="font-medium text-gray-900 capitalize group-hover:text-blue-600 transition-colors">{task.agent_type} Agent</p>
                      <p className="text-sm text-gray-500 truncate max-w-md">
                        {(task.input_data as { query?: string })?.query || 'No query'}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      <span className={`inline-flex px-2 py-1 rounded-full text-xs font-medium ${
                        task.status === 'completed' ? 'bg-green-100 text-green-800' :
                        task.status === 'failed' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {task.status}
                      </span>
                      <p className="text-xs text-gray-500 mt-1">
                        {new Date(task.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <span className="text-gray-400 group-hover:text-blue-600 group-hover:translate-x-1 transition-all">
                      →
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gray-100 mb-4">
                <Clock className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-gray-600 mb-4">No tasks yet</p>
              <Link
                href="/agents"
                className="inline-flex items-center text-blue-600 hover:text-blue-700 font-medium"
              >
                Start your first task →
              </Link>
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="mt-8 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl shadow-lg p-8 text-white">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold mb-2">Ready to get started?</h2>
              <p className="text-blue-100">
                Choose an agent and describe what you need help with
              </p>
            </div>
            <Link
              href="/agents"
              className="bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors shadow-lg"
            >
              Launch Agents
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
