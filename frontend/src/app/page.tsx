import Link from 'next/link';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="text-2xl font-bold text-primary">NatoloGen</div>
            <div className="flex gap-4">
              <Link href="/login" className="btn-secondary">
                Se connecter
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            NatoloGen
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Plateforme de Génétique Forensique & Calcul de Paternité
          </p>
          <p className="text-lg text-gray-500 mb-12 max-w-2xl mx-auto">
            Une solution sécurisée, traçable et conforme aux standards ISFG
            pour l'analyse des profils STR ADN et le calcul automatisé de
            l'indice de paternité.
          </p>

          <div className="flex gap-4 justify-center">
            <Link href="/dashboard" className="btn-primary">
              Accéder au Tableau de Bord
            </Link>
            <Link href="#features" className="btn-secondary">
              Découvrir les Fonctionnalités
            </Link>
          </div>
        </div>

        <div id="features" className="mt-20 grid md:grid-cols-3 gap-8">
          <div className="card">
            <h3 className="text-lg font-semibold mb-2">🔐 Sécurité</h3>
            <p className="text-gray-600">
              Chiffrement TLS 1.3, authentification JWT, audit WORM complet.
            </p>
          </div>
          <div className="card">
            <h3 className="text-lg font-semibold mb-2">⚡ Performance</h3>
            <p className="text-gray-600">
              Calcul en moins de 50 ms, cache Redis haute vitesse.
            </p>
          </div>
          <div className="card">
            <h3 className="text-lg font-semibold mb-2">✅ Conformité</h3>
            <p className="text-gray-600">
              ISO/IEC 17025, RGPD, PDF/A, standards ISFG.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
