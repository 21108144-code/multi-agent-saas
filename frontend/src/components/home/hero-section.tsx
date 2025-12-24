import Link from 'next/link';
import { ArrowRight, Bot, Sparkles } from 'lucide-react';

export function HeroSection() {
  return (
    <section className="text-center py-16">
      <div className="flex items-center justify-center gap-2 mb-6">
        <div className="flex items-center gap-2 bg-primary-50 text-primary-700 px-4 py-2 rounded-full text-sm font-medium">
          <Sparkles className="h-4 w-4" />
          Powered by LangChain + Groq AI
        </div>
      </div>
      
      <h1 className="text-5xl md:text-6xl font-bold text-slate-900 mb-6">
        Multi-Agent AI Platform
      </h1>
      
      <p className="text-xl text-slate-600 max-w-3xl mx-auto mb-8">
        Harness the power of specialized AI agents for research, planning, decision-making, 
        and code generation. All running on free, open-source infrastructure.
      </p>
      
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
        <Link href="/agents" className="btn-primary text-lg px-8 py-3 flex items-center gap-2">
          Get Started
          <ArrowRight className="h-5 w-5" />
        </Link>
        <Link href="/docs" className="btn-secondary text-lg px-8 py-3">
          View Documentation
        </Link>
      </div>
      
      <div className="mt-16 flex items-center justify-center gap-8 text-slate-500 text-sm">
        <div className="flex items-center gap-2">
          <Bot className="h-5 w-5 text-primary-500" />
          <span>4 Specialized Agents</span>
        </div>
        <div>•</div>
        <div>100% Free APIs</div>
        <div>•</div>
        <div>Open Source</div>
        <div>•</div>
        <div>Self-Hostable</div>
      </div>
    </section>
  );
}
