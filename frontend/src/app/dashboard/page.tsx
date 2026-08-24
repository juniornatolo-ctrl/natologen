'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

export default function DashboardPage() {
  const [activeTab, setActiveTab] = useState('profiles');

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="text-2xl font-bold text-primary">NatoloGen</div>
            <div className="flex gap-4">
              <Link href="/dashboard" className="text-primary font-medium">
                Tableau de Bord
              </Link>
              <button className="btn-secondary">Déconnexion</button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold mb-8">Tableau de Bord</h1>

        {/* Stats */}
        <div className="grid md:grid-cols-4 gap-4 mb-8">
          <div className="card">
            <p className="text-gray-600 text-sm">Profils ADN</p>
            <p className="text-3xl font-bold text-primary">0</p>
          </div>
          <div className="card">
            <p className="text-gray-600 text-sm">Analyses</p>
            <p className="text-3xl font-bold text-primary">0</p>
          </div>
          <div className="card">
            <p className="text-gray-600 text-sm">Rapports</p>
            <p className="text-3xl font-bold text-primary">0</p>
          </div>
          <div className="card">
            <p className="text-gray-600 text-sm">Utilisateurs</p>
            <p className="text-3xl font-bold text-primary">1</p>
          </div>
        </div>

        {/* Tabs */}
        <div className="card">
          <div className="border-b flex gap-4 mb-6">
            <button
              onClick={() => setActiveTab('profiles')}
              className={`pb-2 font-medium ${
                activeTab === 'profiles'
                  ? 'border-b-2 border-primary text-primary'
                  : 'text-gray-600'
              }`}
            >
              Profils ADN
            </button>
            <button
              onClick={() => setActiveTab('sessions')}
              className={`pb-2 font-medium ${
                activeTab === 'sessions'
                  ? 'border-b-2 border-primary text-primary'
                  : 'text-gray-600'
              }`}
            >
              Analyses
            </button>
            <button
              onClick={() => setActiveTab('reports')}
              className={`pb-2 font-medium ${
                activeTab === 'reports'
                  ? 'border-b-2 border-primary text-primary'
                  : 'text-gray-600'
              }`}
            >
              Rapports
            </button>
          </div>

          {activeTab === 'profiles' && (
            <div>
              <button className="btn-primary mb-4">+ Nouveau Profil</button>
              <p className="text-gray-600">Aucun profil ADN pour le moment.</p>
            </div>
          )}

          {activeTab === 'sessions' && (
            <div>
              <button className="btn-primary mb-4">+ Nouvelle Analyse</button>
              <p className="text-gray-600">Aucune analyse pour le moment.</p>
            </div>
          )}

          {activeTab === 'reports' && (
            <div>
              <p className="text-gray-600">Aucun rapport pour le moment.</p>
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
