import { ExternalLink, CheckCircle } from 'lucide-react';

interface Source {
  title: string;
  url?: string;
  type: string;
  snippet: string;
}

interface ResearchData {
  summary: string;
  key_points: string[];
  sources: Source[];
  confidence: number;
  follow_up_questions: string[];
}

export function ResearchResult({ data }: { data: ResearchData }) {
  if (!data) return null;

  const confidencePercent = Math.round((data.confidence || 0) * 100);

  return (
    <div className="space-y-6">
      {/* Summary */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">Summary</h4>
        <p className="text-slate-700 leading-relaxed">{data.summary}</p>
      </div>

      {/* Confidence Score */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">Confidence Score</h4>
        <div className="flex items-center gap-3">
          <div className="flex-1 bg-slate-200 rounded-full h-3">
            <div
              className="bg-primary-500 h-3 rounded-full transition-all"
              style={{ width: `${confidencePercent}%` }}
            />
          </div>
          <span className="text-sm font-medium text-slate-600">{confidencePercent}%</span>
        </div>
      </div>

      {/* Key Points */}
      {data.key_points?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Key Points</h4>
          <ul className="space-y-2">
            {data.key_points.map((point, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <CheckCircle className="h-5 w-5 text-green-500 flex-shrink-0 mt-0.5" />
                <span className="text-slate-700">{point}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Sources */}
      {data.sources?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Sources</h4>
          <div className="space-y-3">
            {data.sources.map((source, idx) => (
              <div key={idx} className="bg-slate-50 rounded-lg p-3">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex-1">
                    <div className="font-medium text-slate-900">{source.title}</div>
                    <div className="text-sm text-slate-500 mt-1">{source.snippet}</div>
                  </div>
                  {source.url && (
                    <a
                      href={source.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary-600 hover:text-primary-700"
                    >
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  )}
                </div>
                <span className="inline-block mt-2 text-xs bg-slate-200 text-slate-600 px-2 py-1 rounded">
                  {source.type}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Follow-up Questions */}
      {data.follow_up_questions?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Suggested Follow-up Questions</h4>
          <ul className="list-disc list-inside space-y-1 text-slate-600">
            {data.follow_up_questions.map((q, idx) => (
              <li key={idx}>{q}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
