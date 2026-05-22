import { createBrowserRouter, Navigate, Outlet, useLocation } from 'react-router-dom';
import React, { useEffect, useState } from 'react';
import Landing from './pages/Landing';
import Layout from './components/layout/Layout';
import Dashboard from './pages/Dashboard';
import { useAuthStore } from './store/authStore';
import apiClient from './api/client';
import { Toaster } from 'react-hot-toast';

const Root = () => {
  const setUser = useAuthStore((state) => state.setUser);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Hydrate auth state
    apiClient.get('/auth/me')
      .then((res) => setUser(res.data))
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, [setUser]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F7F5F0]">
        <div className="flex flex-col items-center gap-4">
          <div className="w-8 h-8 border-4 border-[#FF5C2E] border-t-transparent rounded-full animate-spin" />
          <span className="text-sm font-mono text-gray-500 animate-pulse">Scouting session...</span>
        </div>
      </div>
    );
  }

  return (
    <>
      <Toaster 
        position="bottom-right"
        toastOptions={{
          className: 'font-sans text-sm',
          duration: 4000,
          style: {
            background: '#fff',
            color: '#111827',
            border: '1px solid #e5e7eb',
            borderRadius: '8px',
            boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
          },
        }}
      />
      <Outlet />
    </>
  );
};

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const location = useLocation();
  
  if (!isAuthenticated) {
    return <Navigate to="/" state={{ from: location }} replace />;
  }
  return <>{children}</>;
};

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Root />,
    children: [
      { 
        index: true, 
        element: <Landing /> 
      },
      {
        path: 'onboarding',
        element: (
          <ProtectedRoute>
            <div className="min-h-screen flex items-center justify-center p-6 bg-[#F7F5F0]">
              <div className="w-full max-w-md bg-white p-8 rounded-2xl border border-gray-200 shadow-xl">
                 <h1 className="text-2xl font-bold mb-6">Let's get your inbox sorted.</h1>
                 {/* Onboarding checklist will go here in next checkpoint */}
                 <div className="space-y-4">
                   <div className="flex items-center gap-3 text-green-600">
                     <div className="w-5 h-5 rounded-full border-2 border-current flex items-center justify-center text-[10px] font-bold">✓</div>
                     <span>Gmail connected — Scout found your inbox.</span>
                   </div>
                   <div className="flex items-center gap-3 text-gray-400">
                     <div className="w-5 h-5 rounded-full border-2 border-current" />
                     <span>Set Telegram alerts (optional)</span>
                   </div>
                   <div className="flex items-center gap-3 text-gray-400">
                     <div className="w-5 h-5 rounded-full border-2 border-current" />
                     <span>Add your first rule (optional)</span>
                   </div>
                 </div>
                 <button 
                   onClick={() => window.location.href = '/dashboard'}
                   className="w-full mt-8 py-3 bg-[#FF5C2E] text-white font-bold rounded-lg hover:bg-[#ff4e1a] transition-colors"
                 >
                   Start scouting →
                 </button>
              </div>
            </div>
          </ProtectedRoute>
        )
      },
      {
        path: 'dashboard',
        element: (
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        ),
        children: [
          {
            index: true,
            element: <Dashboard />,
          },
        ],
      },
    ],
  },
]);
