import { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

// 1. Define the shape of our expected backend data
interface MetricsData {
  ai_percentage: number;
  estimated_hours_saved: number;
  total_loc: number;
  total_commits: number;
  timeline: Array<{
    hash: string;
    lines_added: number;
  }>;
}

export default function Dashboard() {
  // 2. Replace 'any' with our new interface
  const [metrics, setMetrics] = useState<MetricsData | null>(null);
  const [repoPath, setRepoPath] = useState('');
  const [loading, setLoading] = useState(false);

  const scanRepo = async () => {
    setLoading(true);
    try {
      await fetch('http://localhost:8000/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: repoPath })
      });
      const res = await fetch('http://localhost:8000/api/metrics');
      const data = await res.json();
      setMetrics(data);
    } catch (error) {
      console.error("Failed to fetch metrics:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8 font-sans">
      <div className="max-w-5xl mx-auto">
        <header className="mb-8 border-b border-gray-700 pb-4">
          <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500">
            Melty Metrics
          </h1>
          <p className="text-gray-400">Quantifying your AI-assisted velocity.</p>
        </header>

        <div className="flex gap-4 mb-8">
          <input 
            type="text" 
            placeholder="Absolute path to local .git repository..."
            className="flex-1 bg-gray-800 border border-gray-700 rounded-lg p-3 text-white focus:outline-none focus:border-blue-500"
            value={repoPath}
            onChange={(e) => setRepoPath(e.target.value)}
          />
          <button 
            onClick={scanRepo}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-800 disabled:cursor-not-allowed px-6 py-3 rounded-lg font-medium transition-colors"
          >
            {loading ? 'Scanning...' : 'Analyze Repo'}
          </button>
        </div>

        {metrics && (
          <>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              <div className="bg-gray-800 p-6 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-sm">AI Code Generation</p>
                <p className="text-4xl font-bold text-blue-400">{metrics.ai_percentage}%</p>
              </div>
              <div className="bg-gray-800 p-6 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-sm">Est. Hours Saved</p>
                <p className="text-4xl font-bold text-green-400">{metrics.estimated_hours_saved}h</p>
              </div>
              <div className="bg-gray-800 p-6 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-sm">Lines Added</p>
                <p className="text-4xl font-bold">{metrics.total_loc}</p>
              </div>
              <div className="bg-gray-800 p-6 rounded-xl border border-gray-700">
                <p className="text-gray-400 text-sm">Total Commits</p>
                <p className="text-4xl font-bold">{metrics.total_commits}</p>
              </div>
            </div>

            <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 h-96">
              <h3 className="text-xl font-bold mb-4">Recent Commit Velocity</h3>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={metrics.timeline}>
                  <XAxis 
  dataKey="message" 
  stroke="#9ca3af" 
  angle={-45} 
  textAnchor="end" 
  height={80} 
  tick={{ fontSize: 12, fill: '#9ca3af' }} 
  tickMargin={5}
/>
                  <YAxis stroke="#9ca3af" />
                  <Tooltip cursor={{fill: '#374151'}} contentStyle={{backgroundColor: '#1f2937', border: 'none'}} />
                  <Bar dataKey="lines_added" fill="#3b82f6" name="Lines Added" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </>
        )}
      </div>
    </div>
  );
}