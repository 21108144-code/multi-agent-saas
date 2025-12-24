import { CheckCircle, Clock, AlertTriangle, Target } from 'lucide-react';

interface TaskItem {
  id: string;
  title: string;
  description?: string;
  priority: string;
  estimated_hours?: number;
  dependencies: string[];
  completed: boolean;
}

interface Milestone {
  id: string;
  title: string;
  target_date?: string;
  tasks: string[];
}

interface PlanningData {
  project_name: string;
  description: string;
  tasks: TaskItem[];
  milestones: Milestone[];
  timeline_summary: string;
  risks: string[];
  recommendations: string[];
}

const priorityColors: Record<string, string> = {
  low: 'bg-slate-100 text-slate-600',
  medium: 'bg-blue-100 text-blue-600',
  high: 'bg-orange-100 text-orange-600',
  critical: 'bg-red-100 text-red-600',
};

export function PlanningResult({ data }: { data: PlanningData }) {
  if (!data) return null;

  return (
    <div className="space-y-6">
      {/* Project Overview */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">{data.project_name}</h4>
        <p className="text-slate-600">{data.description}</p>
      </div>

      {/* Timeline Summary */}
      <div className="bg-primary-50 border border-primary-200 rounded-lg p-4">
        <div className="flex items-center gap-2 text-primary-700 font-medium mb-1">
          <Clock className="h-5 w-5" />
          Timeline Summary
        </div>
        <p className="text-primary-800">{data.timeline_summary}</p>
      </div>

      {/* Tasks */}
      {data.tasks?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-3">Tasks ({data.tasks.length})</h4>
          <div className="space-y-2">
            {data.tasks.map((task) => (
              <div
                key={task.id}
                className="bg-white border border-slate-200 rounded-lg p-4 hover:shadow-sm transition-shadow"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <div className={`mt-0.5 ${task.completed ? 'text-green-500' : 'text-slate-300'}`}>
                      <CheckCircle className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="font-medium text-slate-900">{task.title}</div>
                      {task.description && (
                        <div className="text-sm text-slate-500 mt-1">{task.description}</div>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`text-xs px-2 py-1 rounded ${priorityColors[task.priority] || priorityColors.medium}`}>
                      {task.priority}
                    </span>
                    {task.estimated_hours && (
                      <span className="text-xs text-slate-500">
                        {task.estimated_hours}h
                      </span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Milestones */}
      {data.milestones?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-3">Milestones</h4>
          <div className="grid gap-3">
            {data.milestones.map((milestone) => (
              <div
                key={milestone.id}
                className="bg-gradient-to-r from-secondary-50 to-primary-50 border border-secondary-200 rounded-lg p-4"
              >
                <div className="flex items-center gap-2 mb-1">
                  <Target className="h-5 w-5 text-secondary-600" />
                  <span className="font-medium text-slate-900">{milestone.title}</span>
                </div>
                {milestone.target_date && (
                  <div className="text-sm text-slate-500">Target: {milestone.target_date}</div>
                )}
                <div className="text-sm text-slate-500 mt-1">
                  {milestone.tasks.length} tasks
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risks */}
      {data.risks?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2 flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-orange-500" />
            Identified Risks
          </h4>
          <ul className="space-y-1">
            {data.risks.map((risk, idx) => (
              <li key={idx} className="text-slate-600 text-sm flex items-start gap-2">
                <span className="text-orange-400">•</span>
                {risk}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Recommendations */}
      {data.recommendations?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Recommendations</h4>
          <ul className="space-y-1">
            {data.recommendations.map((rec, idx) => (
              <li key={idx} className="text-slate-600 text-sm flex items-start gap-2">
                <span className="text-green-500">✓</span>
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
