import React from 'react';
import { useAuthStore } from '../store/authStore';
import { Navigate } from 'react-router-dom';

const Landing: React.FC = () => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className="min-h-screen bg-[#F7F5F0] font-sans selection:bg-[#FF5C2E] selection:text-white">
      {/* Top Bar */}
      <nav className="sticky top-0 z-50 bg-[#F7F5F0]/80 backdrop-blur-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <span className="text-[16px] font-semibold tracking-tight text-gray-900">Scout</span>
          <a 
            href={`${apiBaseUrl}/auth/login`}
            className="px-4 py-2 bg-[#FF5C2E] text-white text-sm font-medium rounded hover:bg-[#ff4e1a] transition-colors"
          >
            Try Scout free
          </a>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-24 px-6 text-center">
        <div className="max-w-4xl mx-auto">
          <span className="text-[12px] font-bold uppercase tracking-[0.1em] text-[#FF5C2E] mb-4 block">
            Gmail automation that actually works
          </span>
          <h1 className="text-[48px] md:text-6xl font-bold text-gray-900 leading-[1.1] mb-6">
            Your inbox, <span className="text-[#FF5C2E]">scouted.</span>
          </h1>
          <p className="text-[16px] md:text-xl text-gray-600 max-w-[480px] mx-auto leading-relaxed mb-10">
            Scout reads your inbox so you don't have to. It sorts, scores, and flags what actually needs your attention — every five minutes, automatically.
          </p>
          <a 
            href={`${apiBaseUrl}/auth/login`}
            className="inline-block px-8 py-4 bg-[#FF5C2E] text-white text-lg font-semibold rounded hover:bg-[#ff4e1a] transition-all transform hover:scale-[1.02] shadow-lg shadow-[#FF5C2E]/20"
          >
            Connect Gmail and start
          </a>
          <p className="mt-6 text-[12px] font-mono text-gray-400">
            Free forever. Read-only access. No email sent on your behalf.
          </p>

          {/* Browser Frame Mockup */}
          <div className="mt-20 max-w-4xl mx-auto rounded-xl border border-gray-200 bg-white shadow-2xl overflow-hidden aspect-video relative group">
            <div className="absolute inset-0 bg-gradient-to-br from-gray-50 to-white flex items-center justify-center">
               {/* Simplified Dashboard Mockup Content */}
               <div className="w-full h-full p-8 flex flex-col gap-6 opacity-60">
                 <div className="h-8 w-48 bg-gray-100 rounded" />
                 <div className="flex gap-4">
                   {[1,2,3,4].map(i => <div key={i} className="h-24 flex-1 bg-gray-50 border border-gray-100 rounded-lg" />)}
                 </div>
                 <div className="flex-1 border border-gray-100 rounded-lg p-4 flex flex-col gap-4">
                    {[1,2,3,4,5].map(i => (
                      <div key={i} className="flex items-center gap-4 border-b border-gray-50 pb-4 last:border-0">
                        <div className="w-2 h-2 rounded-full bg-[#FF5C2E]" />
                        <div className="w-8 h-8 rounded-full bg-gray-100" />
                        <div className="flex-1 space-y-2">
                          <div className="h-3 w-1/4 bg-gray-100 rounded" />
                          <div className="h-2 w-3/4 bg-gray-50 rounded" />
                        </div>
                        <div className="w-16 h-6 bg-gray-50 rounded-full" />
                      </div>
                    ))}
                 </div>
               </div>
            </div>
            <div className="absolute inset-0 flex items-center justify-center bg-white/10 backdrop-blur-[2px] transition-all group-hover:backdrop-blur-0" />
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="bg-white py-24 px-6 border-y border-gray-100">
        <div className="max-w-7xl mx-auto">
          <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-gray-400 mb-16 block text-center">
            HOW IT WORKS
          </span>
          <div className="grid md:grid-cols-3 gap-12 lg:gap-24">
            <div className="space-y-4">
              <span className="text-3xl font-mono text-gray-200">01 /</span>
              <h3 className="text-xl font-bold text-gray-900">Connect once</h3>
              <p className="text-gray-600 leading-relaxed">
                Link your Gmail in 30 seconds. Scout only asks for read access and the ability to add labels.
              </p>
            </div>
            <div className="space-y-4">
              <span className="text-3xl font-mono text-gray-200">02 /</span>
              <h3 className="text-xl font-bold text-gray-900">Scout does the work</h3>
              <p className="text-gray-600 leading-relaxed">
                Every five minutes, Scout fetches new emails, runs them through AI classification, and scores each one from 0 to 100.
              </p>
            </div>
            <div className="space-y-4">
              <span className="text-3xl font-mono text-gray-200">03 /</span>
              <h3 className="text-xl font-bold text-gray-900">You see what matters</h3>
              <p className="text-gray-600 leading-relaxed">
                High-priority emails surface to the top. Spam and newsletters stay buried. Urgent messages ping you on Telegram instantly.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-6">
          <span className="text-gray-400 font-semibold">Scout</span>
          <span className="text-[12px] font-mono text-gray-400">
            Read-only Gmail access. Built for one inbox.
          </span>
        </div>
      </footer>
    </div>
  );
};

export default Landing;
