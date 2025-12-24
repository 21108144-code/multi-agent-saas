import { ThumbsUp, ThumbsDown, Award, AlertTriangle, ArrowRight } from 'lucide-react';

interface ProCon {
  point: string;
  weight: number;
}

interface Option {
  id: string;
  name: string;
  description: string;
  pros: ProCon[];
  cons: ProCon[];
  score: number;
  cost?: string;
  effort?: string;
}

interface DecisionData {
  question: string;
  options: Option[];
  recommendation: string;
  recommendation_reason: string;
  confidence: number;
  risk_assessment: string;
  next_steps: string[];
}

export function DecisionResult({ data }: { data: DecisionData }) {
  if (!data) return null;

  const sortedOptions = [...(data.options || [])].sort((a, b) => b.score - a.score);
  const confidencePercent = Math.round((data.confidence || 0) * 100);

  return (
    <div className="space-y-6">
      {/* Question */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">Decision Question</h4>
        <p className="text-slate-700 text-lg">{data.question}</p>
      </div>

      {/* Recommendation */}
      <div className="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 rounded-xl p-5">
        <div className="flex items-center gap-2 mb-2">
          <Award className="h-6 w-6 text-green-600" />
          <h4 className="font-semibold text-green-800">Recommendation</h4>
          <span className="ml-auto text-sm text-green-600 font-medium">
            {confidencePercent}% confidence
          </span>
        </div>
        <p className="text-green-900 font-medium text-lg mb-2">{data.recommendation}</p>
        <p className="text-green-700">{data.recommendation_reason}</p>
      </div>

      {/* Options Comparison */}
      {sortedOptions.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-3">Options Analysis</h4>
          <div className="space-y-4">
            {sortedOptions.map((option, idx) => (
              <div
                key={option.id}
                className={`border rounded-xl p-5 ${
                  idx === 0 ? 'border-green-300 bg-green-50/50' : 'border-slate-200'
                }`}
              >
                <div className="flex items-start justify-between gap-4 mb-4">
                  <div>
                    <div className="flex items-center gap-2">
                      {idx === 0 && <Award className="h-5 w-5 text-green-600" />}
                      <h5 className="font-semibold text-slate-900">{option.name}</h5>
                    </div>
                    <p className="text-slate-600 text-sm mt-1">{option.description}</p>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-slate-900">{option.score}</div>
                    <div className="text-xs text-slate-500">score</div>
                  </div>
                </div>

                <div className="grid md:grid-cols-2 gap-4">
                  {/* Pros */}
                  <div className="bg-green-50 rounded-lg p-3">
                    <div className="flex items-center gap-1 text-green-700 font-medium text-sm mb-2">
                      <ThumbsUp className="h-4 w-4" />
                      Pros
                    </div>
                    <ul className="space-y-1">
                      {option.pros?.map((pro, i) => (
                        <li key={i} className="text-sm text-green-800 flex items-start gap-1">
                          <span>+</span> {pro.point}
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Cons */}
                  <div className="bg-red-50 rounded-lg p-3">
                    <div className="flex items-center gap-1 text-red-700 font-medium text-sm mb-2">
                      <ThumbsDown className="h-4 w-4" />
                      Cons
                    </div>
                    <ul className="space-y-1">
                      {option.cons?.map((con, i) => (
                        <li key={i} className="text-sm text-red-800 flex items-start gap-1">
                          <span>-</span> {con.point}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                {(option.cost || option.effort) && (
                  <div className="flex gap-4 mt-3 text-sm text-slate-600">
                    {option.cost && <span>💰 Cost: {option.cost}</span>}
                    {option.effort && <span>⏱️ Effort: {option.effort}</span>}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risk Assessment */}
      <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
        <div className="flex items-center gap-2 text-orange-700 font-medium mb-2">
          <AlertTriangle className="h-5 w-5" />
          Risk Assessment
        </div>
        <p className="text-orange-800">{data.risk_assessment}</p>
      </div>

      {/* Next Steps */}
      {data.next_steps?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Next Steps</h4>
          <ul className="space-y-2">
            {data.next_steps.map((step, idx) => (
              <li key={idx} className="flex items-center gap-2 text-slate-700">
                <ArrowRight className="h-4 w-4 text-primary-500" />
                {step}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
