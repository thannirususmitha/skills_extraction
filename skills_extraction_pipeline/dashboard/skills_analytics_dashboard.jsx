import React, { useState, useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, AreaChart, Area } from 'recharts';

const rawData = {
  "top_skills": [{"skill": "Python", "count": 3424, "pct": 44.6}, {"skill": "SQL", "count": 2960, "pct": 38.5}, {"skill": "Communication", "count": 2637, "pct": 34.3}, {"skill": "Artificial Intelligence", "count": 2209, "pct": 28.7}, {"skill": "Management", "count": 2117, "pct": 27.5}, {"skill": "Machine Learning", "count": 2084, "pct": 27.1}, {"skill": "AWS", "count": 2077, "pct": 27.0}, {"skill": "Java", "count": 2033, "pct": 26.5}, {"skill": "Security", "count": 1552, "pct": 20.2}, {"skill": "Data Science", "count": 1525, "pct": 19.8}, {"skill": "Problem-Solving", "count": 1498, "pct": 19.5}, {"skill": "Agile", "count": 1415, "pct": 18.4}, {"skill": "CI/CD", "count": 1405, "pct": 18.3}, {"skill": "Collaboration", "count": 1328, "pct": 17.3}, {"skill": "React", "count": 1287, "pct": 16.7}, {"skill": "Azure", "count": 1243, "pct": 16.2}, {"skill": "Reliability", "count": 1224, "pct": 15.9}, {"skill": "Documentation", "count": 1143, "pct": 14.9}, {"skill": "Research", "count": 1136, "pct": 14.8}, {"skill": "Javascript", "count": 1103, "pct": 14.4}, {"skill": "Git", "count": 988, "pct": 12.9}, {"skill": "Leadership", "count": 955, "pct": 12.4}, {"skill": "Training", "count": 942, "pct": 12.3}, {"skill": "Innovation", "count": 942, "pct": 12.3}, {"skill": "Typescript", "count": 913, "pct": 11.9}, {"skill": "GCP", "count": 885, "pct": 11.5}, {"skill": "Business Intelligence", "count": 874, "pct": 11.4}, {"skill": "ETL", "count": 817, "pct": 10.6}, {"skill": "Data Engineering", "count": 794, "pct": 10.3}, {"skill": "Kubernetes", "count": 716, "pct": 9.3}, {"skill": "Docker", "count": 710, "pct": 9.2}, {"skill": "Spark", "count": 688, "pct": 9.0}, {"skill": "DevOps", "count": 653, "pct": 8.5}, {"skill": "Tableau", "count": 610, "pct": 7.9}, {"skill": "Go", "count": 591, "pct": 7.7}, {"skill": "Snowflake", "count": 563, "pct": 7.3}, {"skill": "Kafka", "count": 546, "pct": 7.1}],
  "total_records": 7685,
  "total_skills": 95038,
  "unique_skills": 409,
  "avg_per_job": 12.4,
  "distribution": {"0": 125, "1": 172, "2": 312, "3": 292, "4": 306, "5": 327, "6": 384, "7": 411, "8": 442, "9": 408, "10": 394, "11": 399, "12": 346, "13": 372, "14": 328, "15": 302, "16": 345, "17": 241, "18": 216, "19": 199, "20": 185},
  "records_with_skills": 7560,
  "records_no_skills": 125
};

const skillCategories = {
  'Programming': ['Python', 'Java', 'Javascript', 'Typescript', 'Go', 'C++'],
  'Cloud': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes'],
  'Data/ML': ['Machine Learning', 'Artificial Intelligence', 'Data Science', 'Spark', 'ETL', 'Data Engineering', 'Snowflake', 'Kafka', 'Business Intelligence', 'Tableau'],
  'Web': ['React', 'Angular', 'Vue', 'Next.js', 'Javascript', 'Typescript'],
  'DevOps': ['CI/CD', 'Docker', 'Kubernetes', 'Git', 'DevOps', 'Agile'],
  'Soft Skills': ['Communication', 'Management', 'Problem-Solving', 'Collaboration', 'Leadership', 'Innovation']
};

const COLORS = ['#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899', '#f43f5e', '#f97316', '#eab308', '#22c55e', '#14b8a6', '#06b6d4', '#3b82f6'];

export default function Dashboard() {
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [topN, setTopN] = useState(15);
  const [activeTab, setActiveTab] = useState('overview');

  const filteredSkills = useMemo(() => {
    if (selectedCategory === 'All') return rawData.top_skills.slice(0, topN);
    const categorySkills = skillCategories[selectedCategory] || [];
    return rawData.top_skills.filter(s => categorySkills.some(cs => s.skill.toLowerCase().includes(cs.toLowerCase()))).slice(0, topN);
  }, [selectedCategory, topN]);

  const categoryData = useMemo(() => {
    return Object.entries(skillCategories).map(([category, skills]) => {
      const count = skills.reduce((sum, skill) => {
        const found = rawData.top_skills.find(s => s.skill.toLowerCase() === skill.toLowerCase());
        return sum + (found ? found.count : 0);
      }, 0);
      return { category, count };
    }).sort((a, b) => b.count - a.count);
  }, []);

  const distributionData = useMemo(() => {
    return Object.entries(rawData.distribution).map(([skills, jobs]) => ({ skills: parseInt(skills), jobs })).sort((a, b) => a.skills - b.skills);
  }, []);

  const stats = [
    { label: 'Jobs Analyzed', value: rawData.total_records.toLocaleString(), icon: '📊' },
    { label: 'Skills Extracted', value: rawData.total_skills.toLocaleString(), icon: '🎯' },
    { label: 'Unique Skills', value: rawData.unique_skills, icon: '💡' },
    { label: 'Avg/Job', value: rawData.avg_per_job, icon: '📈' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-950 to-slate-900 text-white p-4">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-6">
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
            Skills Extraction Analytics
          </h1>
          <p className="text-slate-400 text-sm mt-1">Insights from {rawData.total_records.toLocaleString()} Job Descriptions</p>
        </div>

        <div className="grid grid-cols-4 gap-3 mb-6">
          {stats.map((stat, idx) => (
            <div key={idx} className="bg-slate-800/60 rounded-xl p-4 border border-slate-700/50 text-center">
              <span className="text-2xl">{stat.icon}</span>
              <div className="text-xl font-bold mt-1">{stat.value}</div>
              <div className="text-xs text-slate-400">{stat.label}</div>
            </div>
          ))}
        </div>

        <div className="flex gap-2 mb-4">
          {['overview', 'categories', 'distribution', 'insights'].map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${activeTab === tab ? 'bg-purple-600' : 'bg-slate-800/50 text-slate-400 hover:bg-slate-700/50'}`}>
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </div>

        {activeTab === 'overview' && (
          <div className="space-y-4">
            <div className="flex gap-3 bg-slate-800/30 p-3 rounded-xl">
              <select value={selectedCategory} onChange={(e) => setSelectedCategory(e.target.value)}
                className="bg-slate-700 rounded-lg px-3 py-2 text-sm border border-slate-600">
                <option value="All">All Skills</option>
                {Object.keys(skillCategories).map(cat => <option key={cat} value={cat}>{cat}</option>)}
              </select>
              <select value={topN} onChange={(e) => setTopN(parseInt(e.target.value))}
                className="bg-slate-700 rounded-lg px-3 py-2 text-sm border border-slate-600">
                {[10, 15, 20, 30].map(n => <option key={n} value={n}>Top {n}</option>)}
              </select>
            </div>

            <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
              <h2 className="text-lg font-semibold mb-3">Top {selectedCategory === 'All' ? '' : selectedCategory} Skills</h2>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={filteredSkills} layout="vertical" margin={{ left: 90, right: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis type="number" stroke="#9ca3af" fontSize={11} />
                    <YAxis type="category" dataKey="skill" stroke="#9ca3af" width={85} tick={{ fontSize: 11 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }} />
                    <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                      {filteredSkills.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
              <h2 className="text-lg font-semibold mb-3">Top 10 Skills</h2>
              <div className="space-y-2">
                {rawData.top_skills.slice(0, 10).map((skill, idx) => (
                  <div key={skill.skill} className="flex items-center gap-3">
                    <span className="text-slate-400 w-5 text-right">{idx + 1}</span>
                    <span className="w-36 font-medium truncate">{skill.skill}</span>
                    <div className="flex-1 bg-slate-700 rounded-full h-4">
                      <div className="h-4 rounded-full bg-gradient-to-r from-purple-500 to-pink-500" style={{ width: `${skill.pct}%` }} />
                    </div>
                    <span className="text-sm text-slate-400 w-20 text-right">{skill.count.toLocaleString()} ({skill.pct}%)</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'categories' && (
          <div className="grid md:grid-cols-2 gap-4">
            <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
              <h2 className="text-lg font-semibold mb-3">Skills by Category</h2>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={categoryData} cx="50%" cy="50%" innerRadius={50} outerRadius={90} dataKey="count" nameKey="category">
                      {categoryData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="space-y-3">
              {categoryData.map((cat, idx) => (
                <div key={cat.category} className="bg-slate-800/50 rounded-xl p-3 border border-slate-700/50">
                  <div className="flex justify-between mb-2">
                    <span className="font-medium">{cat.category}</span>
                    <span className="text-purple-400 font-bold">{cat.count.toLocaleString()}</span>
                  </div>
                  <div className="bg-slate-700 rounded-full h-2">
                    <div className="h-2 rounded-full" style={{ width: `${(cat.count / categoryData[0].count) * 100}%`, backgroundColor: COLORS[idx] }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'distribution' && (
          <div className="space-y-4">
            <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700/50">
              <h2 className="text-lg font-semibold mb-3">Skills per Job Distribution</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={distributionData}>
                    <defs>
                      <linearGradient id="colorJobs" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis dataKey="skills" stroke="#9ca3af" fontSize={11} />
                    <YAxis stroke="#9ca3af" fontSize={11} />
                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }} />
                    <Area type="monotone" dataKey="jobs" stroke="#8b5cf6" fillOpacity={1} fill="url(#colorJobs)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="bg-slate-800/50 rounded-xl p-4 text-center border border-slate-700/50">
                <div className="text-2xl font-bold text-green-400">8-12</div>
                <div className="text-xs text-slate-400">Most Common Range</div>
              </div>
              <div className="bg-slate-800/50 rounded-xl p-4 text-center border border-slate-700/50">
                <div className="text-2xl font-bold text-purple-400">98.4%</div>
                <div className="text-xs text-slate-400">Extraction Success</div>
              </div>
              <div className="bg-slate-800/50 rounded-xl p-4 text-center border border-slate-700/50">
                <div className="text-2xl font-bold text-pink-400">59</div>
                <div className="text-xs text-slate-400">Max Skills Found</div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'insights' && (
          <div className="grid md:grid-cols-2 gap-4">
            <div className="bg-gradient-to-br from-blue-600/20 to-purple-600/20 rounded-xl p-4 border border-blue-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>🐍</span> Python Dominates</h3>
              <p className="text-sm text-slate-300">Python appears in <span className="text-blue-400 font-bold">44.6%</span> of all job postings, making it the most in-demand skill.</p>
            </div>
            <div className="bg-gradient-to-br from-purple-600/20 to-pink-600/20 rounded-xl p-4 border border-purple-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>🤖</span> AI/ML Focus</h3>
              <p className="text-sm text-slate-300"><span className="text-purple-400 font-bold">28.7%</span> of jobs mention AI, and 27.1% require Machine Learning skills.</p>
            </div>
            <div className="bg-gradient-to-br from-green-600/20 to-teal-600/20 rounded-xl p-4 border border-green-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>☁️</span> Cloud is Essential</h3>
              <p className="text-sm text-slate-300">AWS leads with <span className="text-green-400 font-bold">27%</span>, followed by Azure (16.2%) and GCP (11.5%).</p>
            </div>
            <div className="bg-gradient-to-br from-orange-600/20 to-red-600/20 rounded-xl p-4 border border-orange-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>💬</span> Soft Skills Matter</h3>
              <p className="text-sm text-slate-300">Communication ranks <span className="text-orange-400 font-bold">#3 overall</span> at 34.3%! Soft skills are highly valued.</p>
            </div>
            <div className="bg-gradient-to-br from-cyan-600/20 to-blue-600/20 rounded-xl p-4 border border-cyan-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>⚡</span> Modern Stack</h3>
              <p className="text-sm text-slate-300">React (16.7%), CI/CD (18.3%), Docker (9.2%), Kubernetes (9.3%) show modern dev practices.</p>
            </div>
            <div className="bg-gradient-to-br from-pink-600/20 to-purple-600/20 rounded-xl p-4 border border-pink-500/30">
              <h3 className="font-semibold mb-2 flex items-center gap-2"><span>📊</span> Pipeline Success</h3>
              <p className="text-sm text-slate-300">Extracted <span className="text-pink-400 font-bold">95,038 skills</span> from 7,685 jobs with 98.4% success rate!</p>
            </div>
          </div>
        )}

        <div className="mt-6 text-center text-slate-500 text-xs">
          Generated by Skills Extraction Pipeline • {rawData.total_records.toLocaleString()} jobs • {rawData.unique_skills} unique skills
        </div>
      </div>
    </div>
  );
}
