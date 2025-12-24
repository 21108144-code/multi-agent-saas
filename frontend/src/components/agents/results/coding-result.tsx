'use client';

import { useState } from 'react';
import { Copy, Check, Play, FileCode, TestTube } from 'lucide-react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

interface CodeFile {
  filename: string;
  language: string;
  content: string;
  description: string;
}

interface TestCase {
  name: string;
  description: string;
  code: string;
}

interface CodingData {
  files: CodeFile[];
  tests: TestCase[];
  explanation: string;
  dependencies: string[];
  usage_example: string;
  execution_command?: string;
}

export function CodingResult({ data }: { data: CodingData }) {
  const [copiedFile, setCopiedFile] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'files' | 'tests'>('files');

  if (!data) return null;

  const copyToClipboard = async (content: string, filename: string) => {
    await navigator.clipboard.writeText(content);
    setCopiedFile(filename);
    setTimeout(() => setCopiedFile(null), 2000);
  };

  return (
    <div className="space-y-6">
      {/* Explanation */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">Explanation</h4>
        <p className="text-slate-700">{data.explanation}</p>
      </div>

      {/* Dependencies */}
      {data.dependencies?.length > 0 && (
        <div>
          <h4 className="font-semibold text-slate-900 mb-2">Dependencies</h4>
          <div className="flex flex-wrap gap-2">
            {data.dependencies.map((dep, idx) => (
              <code
                key={idx}
                className="bg-slate-100 text-slate-700 px-2 py-1 rounded text-sm"
              >
                {dep}
              </code>
            ))}
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="border-b border-slate-200">
        <div className="flex gap-4">
          <button
            onClick={() => setActiveTab('files')}
            className={`pb-2 px-1 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'files'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-slate-500 hover:text-slate-700'
            }`}
          >
            <FileCode className="h-4 w-4 inline mr-1" />
            Files ({data.files?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('tests')}
            className={`pb-2 px-1 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'tests'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-slate-500 hover:text-slate-700'
            }`}
          >
            <TestTube className="h-4 w-4 inline mr-1" />
            Tests ({data.tests?.length || 0})
          </button>
        </div>
      </div>

      {/* Code Files */}
      {activeTab === 'files' && data.files?.length > 0 && (
        <div className="space-y-4">
          {data.files.map((file, idx) => (
            <div key={idx} className="rounded-xl overflow-hidden border border-slate-200">
              <div className="bg-slate-800 px-4 py-2 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <FileCode className="h-4 w-4 text-slate-400" />
                  <span className="text-slate-200 font-mono text-sm">{file.filename}</span>
                  <span className="text-slate-500 text-xs">({file.language})</span>
                </div>
                <button
                  onClick={() => copyToClipboard(file.content, file.filename)}
                  className="text-slate-400 hover:text-white transition-colors"
                >
                  {copiedFile === file.filename ? (
                    <Check className="h-4 w-4 text-green-400" />
                  ) : (
                    <Copy className="h-4 w-4" />
                  )}
                </button>
              </div>
              <div className="text-sm text-slate-500 bg-slate-100 px-4 py-2">
                {file.description}
              </div>
              <SyntaxHighlighter
                language={file.language}
                style={vscDarkPlus}
                customStyle={{ margin: 0, borderRadius: 0 }}
              >
                {file.content}
              </SyntaxHighlighter>
            </div>
          ))}
        </div>
      )}

      {/* Tests */}
      {activeTab === 'tests' && data.tests?.length > 0 && (
        <div className="space-y-4">
          {data.tests.map((test, idx) => (
            <div key={idx} className="rounded-xl overflow-hidden border border-slate-200">
              <div className="bg-green-800 px-4 py-2 flex items-center gap-2">
                <TestTube className="h-4 w-4 text-green-200" />
                <span className="text-green-100 font-medium">{test.name}</span>
              </div>
              <div className="text-sm text-slate-500 bg-slate-100 px-4 py-2">
                {test.description}
              </div>
              <SyntaxHighlighter
                language="python"
                style={vscDarkPlus}
                customStyle={{ margin: 0, borderRadius: 0 }}
              >
                {test.code}
              </SyntaxHighlighter>
            </div>
          ))}
        </div>
      )}

      {/* Usage Example */}
      <div>
        <h4 className="font-semibold text-slate-900 mb-2">Usage Example</h4>
        <div className="bg-slate-900 rounded-lg p-4">
          <code className="text-green-400 text-sm whitespace-pre-wrap">
            {data.usage_example}
          </code>
        </div>
      </div>

      {/* Execution Command */}
      {data.execution_command && (
        <div className="flex items-center gap-3 bg-slate-100 rounded-lg p-4">
          <Play className="h-5 w-5 text-primary-600" />
          <code className="text-slate-800 font-mono text-sm flex-1">
            {data.execution_command}
          </code>
          <button
            onClick={() => copyToClipboard(data.execution_command!, 'command')}
            className="text-slate-500 hover:text-slate-700"
          >
            {copiedFile === 'command' ? (
              <Check className="h-4 w-4 text-green-500" />
            ) : (
              <Copy className="h-4 w-4" />
            )}
          </button>
        </div>
      )}
    </div>
  );
}
