'use client';

import { Book, Code, Database, Zap, Shield, Cloud } from 'lucide-react';

export default function DocsPage() {
  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">Documentation</h1>
          <p className="text-xl text-gray-600">
            Everything you need to know about using Multi-Agent SaaS
          </p>
        </div>

        {/* Quick Links */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
          <a
            href="#getting-started"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Zap className="h-8 w-8 text-blue-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Getting Started</h3>
            <p className="text-gray-600">Quick start guide to begin using the platform</p>
          </a>

          <a
            href="#agents"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Code className="h-8 w-8 text-green-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Agent Types</h3>
            <p className="text-gray-600">Learn about Research, Planning, Decision, and Coding agents</p>
          </a>

          <a
            href="#api"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Database className="h-8 w-8 text-purple-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">API Reference</h3>
            <p className="text-gray-600">Complete API documentation and endpoints</p>
          </a>

          <a
            href="#authentication"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Shield className="h-8 w-8 text-red-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Authentication</h3>
            <p className="text-gray-600">Secure your API requests with JWT tokens</p>
          </a>

          <a
            href="#examples"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Book className="h-8 w-8 text-orange-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Examples</h3>
            <p className="text-gray-600">Real-world usage examples and best practices</p>
          </a>

          <a
            href="#deployment"
            className="block p-6 bg-white rounded-lg shadow hover:shadow-lg transition-shadow"
          >
            <Cloud className="h-8 w-8 text-indigo-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Deployment</h3>
            <p className="text-gray-600">Deploy your multi-agent system to production</p>
          </a>
        </div>

        {/* Main Documentation Content */}
        <div className="bg-white rounded-lg shadow-lg p-8 space-y-12">
          {/* Getting Started */}
          <section id="getting-started">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Getting Started</h2>
            <div className="prose max-w-none">
              <p className="text-gray-700 mb-4">
                Welcome to Multi-Agent SaaS! This platform provides four powerful AI agents to help you with various tasks.
              </p>
              <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">Quick Start</h3>
              <ol className="list-decimal list-inside space-y-2 text-gray-700">
                <li>Sign up for an account or log in if you already have one</li>
                <li>Navigate to the Agents page from the top menu</li>
                <li>Select the agent type you want to use</li>
                <li>Enter your query or task description</li>
                <li>Click the run button and wait for results</li>
              </ol>
            </div>
          </section>

          {/* Agents */}
          <section id="agents">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Agent Types</h2>
            <div className="space-y-6">
              <div className="border-l-4 border-blue-500 pl-4">
                <h3 className="text-xl font-semibold text-gray-900 mb-2">Research Agent</h3>
                <p className="text-gray-700 mb-2">
                  Analyzes documents, searches the web, and synthesizes information from multiple sources.
                </p>
                <p className="text-sm text-gray-600">
                  <strong>Use cases:</strong> Market research, competitor analysis, literature reviews, fact-checking
                </p>
              </div>

              <div className="border-l-4 border-green-500 pl-4">
                <h3 className="text-xl font-semibold text-gray-900 mb-2">Planning Agent</h3>
                <p className="text-gray-700 mb-2">
                  Creates detailed project plans with tasks, milestones, and timelines.
                </p>
                <p className="text-sm text-gray-600">
                  <strong>Use cases:</strong> Project management, task breakdown, schedule planning, workflow design
                </p>
              </div>

              <div className="border-l-4 border-purple-500 pl-4">
                <h3 className="text-xl font-semibold text-gray-900 mb-2">Decision Agent</h3>
                <p className="text-gray-700 mb-2">
                  Analyzes options, weighs pros and cons, and provides recommendations.
                </p>
                <p className="text-sm text-gray-600">
                  <strong>Use cases:</strong> Technology choices, vendor selection, strategy decisions, option comparison
                </p>
              </div>

              <div className="border-l-4 border-orange-500 pl-4">
                <h3 className="text-xl font-semibold text-gray-900 mb-2">Coding Agent</h3>
                <p className="text-gray-700 mb-2">
                  Generates production-ready code with tests and documentation in multiple languages.
                </p>
                <p className="text-sm text-gray-600">
                  <strong>Use cases:</strong> Code generation, test creation, refactoring, documentation
                </p>
              </div>
            </div>
          </section>

          {/* API Reference */}
          <section id="api">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">API Reference</h2>
            <div className="space-y-4">
              <p className="text-gray-700">
                Access the complete API documentation with interactive examples:
              </p>
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-block px-6 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition-colors"
              >
                Open API Docs (Swagger UI)
              </a>
              <div className="mt-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-3">Key Endpoints</h3>
                <div className="bg-gray-50 rounded-lg p-4 space-y-2 font-mono text-sm">
                  <div><span className="text-green-600">POST</span> /api/auth/signup - Create new account</div>
                  <div><span className="text-green-600">POST</span> /api/auth/login - Login to account</div>
                  <div><span className="text-green-600">POST</span> /api/agents/research - Run Research Agent</div>
                  <div><span className="text-green-600">POST</span> /api/agents/planning - Run Planning Agent</div>
                  <div><span className="text-green-600">POST</span> /api/agents/decision - Run Decision Agent</div>
                  <div><span className="text-green-600">POST</span> /api/agents/coding - Run Coding Agent</div>
                  <div><span className="text-blue-600">GET</span> /api/tasks - List all tasks</div>
                  <div><span className="text-blue-600">GET</span> /api/health - Check API health</div>
                </div>
              </div>
            </div>
          </section>

          {/* Authentication */}
          <section id="authentication">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Authentication</h2>
            <div className="prose max-w-none">
              <p className="text-gray-700 mb-4">
                All API requests require authentication using JWT tokens.
              </p>
              <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">How it works</h3>
              <ol className="list-decimal list-inside space-y-2 text-gray-700">
                <li>Sign up or log in to receive an access token</li>
                <li>Include the token in the Authorization header: <code className="bg-gray-100 px-2 py-1 rounded">Bearer &lt;token&gt;</code></li>
                <li>Tokens are automatically managed by the frontend</li>
                <li>Tokens expire after 7 days and need to be refreshed</li>
              </ol>
            </div>
          </section>

          {/* Examples */}
          <section id="examples">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Examples</h2>
            <div className="space-y-6">
              <div className="bg-gray-50 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Example: Using Research Agent</h3>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded overflow-x-auto text-sm">
{`curl -X POST "http://localhost:8000/api/agents/research" \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "query": "What are the latest trends in AI?",
    "options": {
      "include_web": true,
      "include_wikipedia": true
    }
  }'`}
                </pre>
              </div>

              <div className="bg-gray-50 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Example: Using Coding Agent</h3>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded overflow-x-auto text-sm">
{`curl -X POST "http://localhost:8000/api/agents/coding" \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "query": "Create a Python function to calculate fibonacci",
    "options": {
      "language": "python",
      "include_tests": true
    }
  }'`}
                </pre>
              </div>
            </div>
          </section>

          {/* Deployment */}
          <section id="deployment">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Deployment</h2>
            <div className="prose max-w-none">
              <p className="text-gray-700 mb-4">
                The application is containerized with Docker for easy deployment.
              </p>
              <h3 className="text-xl font-semibold text-gray-900 mt-6 mb-3">Production Deployment</h3>
              <div className="bg-gray-50 rounded-lg p-4">
                <pre className="text-sm">
{`# Build and start production containers
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop containers
docker-compose down`}
                </pre>
              </div>
              <p className="text-gray-700 mt-4">
                <strong>Environment Variables:</strong> Make sure to set your <code className="bg-gray-100 px-2 py-1 rounded">GROQ_API_KEY</code> in the <code className="bg-gray-100 px-2 py-1 rounded">.env</code> file.
              </p>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
