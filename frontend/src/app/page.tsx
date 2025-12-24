import { HeroSection } from '@/components/home/hero-section';
import { AgentCards } from '@/components/home/agent-cards';
import { FeaturesSection } from '@/components/home/features-section';

export default function Home() {
  return (
    <div className="space-y-16">
      <HeroSection />
      <AgentCards />
      <FeaturesSection />
    </div>
  );
}
