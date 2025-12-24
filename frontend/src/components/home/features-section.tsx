import { Shield, Zap, Globe, Lock, Server, GitBranch } from 'lucide-react';

const features = [
  {
    name: 'Free & Open Source',
    description: 'No paid APIs required. Uses Groq for LLM, ChromaDB for vectors, and DuckDuckGo for search.',
    icon: Globe,
  },
  {
    name: 'Fast Responses',
    description: 'Groq provides ultra-fast inference with Llama 3.1 70B model for quick AI responses.',
    icon: Zap,
  },
  {
    name: 'Secure by Default',
    description: 'JWT authentication, secure endpoints, and sandboxed code execution.',
    icon: Shield,
  },
  {
    name: 'Privacy First',
    description: 'Local embeddings with Sentence Transformers. Your data stays on your infrastructure.',
    icon: Lock,
  },
  {
    name: 'Easy Deployment',
    description: 'Deploy to Vercel (frontend) and Render (backend) with included Docker support.',
    icon: Server,
  },
  {
    name: 'CI/CD Ready',
    description: 'GitHub Actions workflow for automated testing and deployment included.',
    icon: GitBranch,
  },
];

export function FeaturesSection() {
  return (
    <section className="py-16">
      <h2 className="text-3xl font-bold text-slate-900 text-center mb-4">
        Built for Production
      </h2>
      <p className="text-slate-600 text-center mb-12 max-w-2xl mx-auto">
        Enterprise-grade features without the enterprise price tag.
      </p>
      
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
        {features.map((feature) => (
          <div key={feature.name} className="flex gap-4">
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center">
                <feature.icon className="h-6 w-6 text-primary-600" />
              </div>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 mb-2">{feature.name}</h3>
              <p className="text-slate-600 text-sm">{feature.description}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
