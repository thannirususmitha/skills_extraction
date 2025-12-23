import React, { useState, useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, Area, AreaChart } from 'recharts';

// Data from your extraction
const rawData = {
  "top_skills": [{"skill": "Python", "count": 3424, "pct": 44.6}, {"skill": "SQL", "count": 2960, "pct": 38.5}, {"skill": "Communication", "count": 2637, "pct": 34.3}, {"skill": "Artificial Intelligence", "count": 2209, "pct": 28.7}, {"skill": "Management", "count": 2117, "pct": 27.5}, {"skill": "Machine Learning", "count": 2084, "pct": 27.1}, {"skill": "AWS", "count": 2077, "pct": 27.0}, {"skill": "Java", "count": 2033, "pct": 26.5}, {"skill": "Security", "count": 1552, "pct": 20.2}, {"skill": "Data Science", "count": 1525, "pct": 19.8}, {"skill": "Problem-Solving", "count": 1498, "pct": 19.5}, {"skill": "Agile", "count": 1415, "pct": 18.4}, {"skill": "CI/CD", "count": 1405, "pct": 18.3}, {"skill": "Collaboration", "count": 1328, "pct": 17.3}, {"skill": "React", "count": 1287, "pct": 16.7}, {"skill": "Azure", "count": 1243, "pct": 16.2}, {"skill": "Reliability", "count": 1224, "pct": 15.9}, {"skill": "Documentation", "count": 1143, "pct": 14.9}, {"skill": "Research", "count": 1136, "pct": 14.8}, {"skill": "Javascript", "count": 1103, "pct": 14.4}, {"skill": "Git", "count": 988, "pct": 12.9}, {"skill": "Leadership", "count": 955, "pct": 12.4}, {"skill": "Training", "count": 942, "pct": 12.3}, {"skill": "Innovation", "count": 942, "pct": 12.3}, {"skill": "Organization", "count": 924, "pct": 12.0}, {"skill": "Scalability", "count": 913, "pct": 11.9}, {"skill": "Typescript", "count": 913, "pct": 11.9}, {"skill": "GCP", "count": 885, "pct": 11.5}, {"skill": "Business Intelligence", "count": 874, "pct": 11.4}, {"skill": "ETL", "count": 817, "pct": 10.6}, {"skill": "Data Engineering", "count": 794, "pct": 10.3}, {"skill": "Ownership", "count": 784, "pct": 10.2}, {"skill": "REST", "count": 746, "pct": 9.7}, {"skill": "Decision Making", "count": 737, "pct": 9.6}, {"skill": "Planning", "count": 723, "pct": 9.4}, {"skill": "Accuracy", "count": 721, "pct": 9.4}, {"skill": "Kubernetes", "count": 716, "pct": 9.3}, {"skill": "Docker", "count": 710, "pct": 9.2}, {"skill": "Spark", "count": 688, "pct": 9.0}, {"skill": "Spring", "count": 670, "pct": 8.7}, {"skill": "DevOps", "count": 653, "pct": 8.5}, {"skill": "Microservices", "count": 630, "pct": 8.2}, {"skill": "Restful", "count": 613, "pct": 8.0}, {"skill": "Tableau", "count": 610, "pct": 7.9}, {"skill": "Integrity", "count": 595, "pct": 7.7}, {"skill": "Go", "count": 591, "pct": 7.7}, {"skill": "Data Modeling", "count": 579, "pct": 7.5}, {"skill": "Next.js", "count": 579, "pct": 7.5}, {"skill": "Snowflake", "count": 563, "pct": 7.3}, {"skill": "Kafka", "count": 546, "pct": 7.1}],
  "total_records": 7685,
  "total_skills": 95038,
  "unique_skills": 409,
  "avg_per_job": 12.4,
  "distribution": {"0": 125, "1": 172, "2": 312, "3": 292, "4": 306, "5": 327, "6": 384, "7": 411, "8": 442, "9": 408, "10": 394, "11": 399, "12": 346, "13": 372, "14": 328, "15": 302, "16": 345, "17": 241, "18": 216, "19": 199, "20": 185, "21": 186, "22": 191, "23": 127, "24": 103, "25": 85, "26": 73, "27": 63, "28": 46, "29": 55, "30": 55},
  "records_with_skills": 7560,
  "records_no_skills": 125
};

// Skill categories
const skillCategories = {
  'Programming': ['Python', 'Java', 'Javascript', 'Typescript', 'Go', 'C++', 'C#', 'Ruby', 'Scala', 'Kotlin', 'R', 'PHP', 'Swift', 'Rust'],
  'Cloud': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Terraform'],
  'Data/ML': ['Machine Learning', 'Artificial Intelligence', 'Data Science', 'Deep Learning', 'Spark', 'ETL', 'Data Engineering', 'Snowflake', 'Kafka', 'Data Modeling', 'Business Intelligence', 'Tableau'],
  'Web/Frontend': ['React', 'Angular', 'Vue', 'Next.js', 'Javascript', 'Typescript', 'REST', 'Restful', 'Microservices'],
  'DevOps': ['CI/CD', 'Docker', 'Kubernetes', 'Git', 'DevOps', 'Agile', 'Terraform', 'Jenkins'],
  'Soft Skills': ['Communication', 'Management', 'Problem-Solving', 'Collaboration', 'Leadership', 'Innovation', 'Organization', 'Ownership', 'Decision Making', 'Planning', 'Accuracy', 'Integrity', 'Training', 'Research', 'Reliability']
};

const COLORS = ['#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899', '#f43f5e', '#f97316', '#eab308', '#22c55e', '#14b8a6', '#06b6d4', '#3b82f6'];

export default function SkillsDashboard() {
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [topN, setTopN] = useState(20);
  const [activeTab, setActiveTab] = useState('overview');

  // Filter skills by category
  const filteredSkills = useMemo(() => {
    if (selectedCategory === 'All') {
      return rawData.top_skills.slice(0, topN);
    }
    const categorySkills = skillCategories[selectedCategory] || [];
    return rawData.top_skills
      .filter(s => categorySkills.some(cs => s.skill.toLowerCase().includes(cs.toLowerCase())))
      .slice(0, topN);
  }, [selectedCategory, topN]);

  // Category breakdown data
  const categoryData = useMemo(() => {
    return Object.entries(skillCategories).map(([category, skills]) => {
      const count = skills.reduce((sum, skill) => {
        const found = rawData.top_skills.find(s => s.skill.toLowerCase() === skill.toLowerCase());
        return sum + (found ? found.count : 0);
      }, 0);
      return { category, count };
    }).sort((a, b) => b.count - a.count);
  }, []);

  // Distribution data
  const distributionData = useMemo(() => {
    return Object.entries(rawData.distribution)
      .map(([skills, jobs]) => ({ skills: parseInt(skills), jobs }))
      .filter(d => d.skills <= 30)
      .sort((a, b) => a.skills - b.skills);
  }, []);

  // Stats cards
  const stats = [
    { label: 'Total Jobs Analyzed', value: rawData.total_records.toLocaleString(), icon: '📊', color: 'bg-blue-500' },
    { label: 'Skills Extracted', value: rawData.total_skills.toLocaleString(), icon: '🎯', color: 'bg-purple-500' },
    { label: 'Unique Skills', value: rawData.unique_skills, icon: '💡', color: 'bg-green-500' },
    { label: 'Avg Skills/Job', value: rawData.avg_per_job, icon: '📈', color: 'bg-orange-500' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-6">
      {/* Header */}
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mb-2">
            Skills Extraction Analytics
          </h1>
          <p className="text-slate-400">Insights from {rawData.total_records.toLocaleString()} Job Descriptions</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {stats.map((stat, idx) => (
            <div key={idx} className="bg-slate-800/50 backdrop-blur rounded-xl p-5 border border-slate-700/50 hover:border-purple-500/50 transition-all">
              <div className="flex items-center gap-3">
                <span className="text-3xl">{stat.icon}</span>
                <div>
                  <div className="text-2xl font-bold text-white">{stat.value}</div>
                  <div className="text-sm text-slate-400">{stat.label}</div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <div className="flex gap-2 mb-6 flex-wrap">
          {['overview', 'categories', 'distribution', 'insights'].map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                activeTab === tab 
                  ? 'bg-purple-600 text-white' 
                  : 'bg-slate-800/50 text-slate-400 hover:bg-slate-700/50'
              }`}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </div>

        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <div className="space-y-6">
            {/* Filters */}
            <div className="flex flex-wrap gap-4 items-center bg-slate-800/30 p-4 rounded-xl">
              <div>
                <label className="text-sm text-slate-400 block mb-1">Category</label>
                <select 
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="bg-slate-700 text-white rounded-lg px-3 py-2 border border-slate-600"
                >
                  <option value="All">All Skills</option>
                  {Object.keys(skillCategories).map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm text-slate-400 block mb-1">Show Top</label>
                <select 
                  value={topN}
                  onChange={(e) => setTopN(parseInt(e.target.value))}
                  className="bg-slate-700 text-white rounded-lg px-3 py-2 border border-slate-600"
                >
                  {[10, 15, 20, 30, 50].map(n => (
                    <option key={n} value={n}>{n} Skills</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Main Chart */}
            <div className="bg-slate-800/50 backdrop-blur rounded-xl p-6 border border-slate-700/50">
              <h2 className="text-xl font-semibold mb-4">
                Top {filteredSkills.length} {selectedCategory === 'All' ? '' : selectedCategory} Skills
              </h2>
              <div className="h-96">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={filteredSkills} layout="vertical" margin={{ left: 100, right: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis type="number" stroke="#9ca3af" />
                    <YAxis type="category" dataKey="skill" stroke="#9ca3af" width={100} tick={{ fontSize: 12 }} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                      formatter={(value, name) => [value.toLocaleString(), 'Jobs']}
                    />
                    <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                      {filteredSkills.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Top Skills Table */}
            <div className="bg-slate-800/50 backdrop-blur rounded-xl p-6 border border-slate-700/50">
              <h2 className="text-xl font-semibold mb-4">Skills Breakdown</h2>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="text-left text-slate-400 border-b border-slate-700">
                      <th className="pb-3 pr-4">Rank</th>
                      <th className="pb-3 pr-4">Skill</th>
                      <th className="pb-3 pr-4">Count</th>
                      <th className="pb-3 pr-4">% of Jobs</th>
                      <th className="pb-3">Distribution</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredSkills.slice(0, 15).map((skill, idx) => (
                      <tr key={skill.skill} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                        <td className="py-3 pr-4 text-slate-400">{idx + 1}</td>
                        <td className="py-3 pr-4 font-medium">{skill.skill}</td>
                        <td className="py-3 pr-4">{skill.count.toLocaleString()}</td>
                        <td className="py-3 pr-4">{skill.pct}%</td>
                        <td className="py-3">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 bg-slate-700 rounded-full h-2 max-w-32">
                              <div 
                                className="h-2 rounded-full bg-gradient-to-r from-purple-500 to-pink-500"
                                style={{ width: `${skill.pct}%` }}
                              />
                            </div>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* Categories Tab */}
        {activeTab === 'categories' && (
          <div className="grid md:grid-cols-2 gap-6">
            {/* Pie Chart */}
            <div className="bg-slate-800/50 backdrop-blur rounded-xl p-6 border border-slate-700/50">
              <h2 className="text-xl font-semibold mb-4">Skills by Category</h2>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={categoryData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      dataKey="count"
                      nameKey="category"
                      label={({ category, percent }) => `${category}: ${(percent * 100).toFixed(0)}%`}
                      labelLine={false}
                    >
                      {categoryData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                      formatter={(value) => [value.toLocaleString(), 'Mentions']}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Category Cards */}
            <div className="space-y-4">
              {categoryData.map((cat, idx) => (
                <div key={cat.category} className="bg-slate-800/50 backdrop-blur rounded-xl p-4 border border-slate-700/50 hover:border-purple-500/50 transition-all">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold">{cat.category}</span>
                    <span className="text-purple-400 font-bold">{cat.count.toLocaleString()}</span>
                  </div>
                  <div className="bg-slate-700 rounded-full h-3">
                    <div 
                      className="h-3 rounded-full transition-all duration-500"
                      style={{ 
                        width: `${(cat.count / categoryData[0].count) * 100}%`,
                        backgroundColor: COLORS[idx % COLORS.length]
                      }}
                    />
                  </div>
                  <div className="mt-2 text-xs text-slate-400">
                    {skillCategories[cat.category]?.slice(0, 5).join(', ')}...
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Distribution Tab */}
        {activeTab === 'distribution' && (
          <div className="space-y-6">
            <div className="bg-slate-800/50 backdrop-blur rounded-xl p-6 border border-slate-700/50">
              <h2 className="text-xl font-semibold mb-4">Skills per Job Distribution</h2>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={distributionData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorJobs" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis dataKey="skills" stroke="#9ca3af" label={{ value: 'Number of Skills', position: 'bottom', fill: '#9ca3af' }} />
                    <YAxis stroke="#9ca3af" label={{ value: 'Jobs', angle: -90, position: 'insideLeft', fill: '#9ca3af' }} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                      formatter={(value) => [value.toLocaleString(), 'Jobs']}
                      labelFormatter={(value) => `${value} skills`}
                    />
                    <Area type="monotone" dataKey="jobs" stroke="#8b5cf6" fillOpacity={1} fill="url(#colorJobs)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-4 grid grid-cols-3 gap-4 text-center">
                <div className="bg-slate-700/50 rounded-lg p-3">
                  <div className="text-2xl font-bold text-green-400">8-12</div>
                  <div className="text-sm text-slate-400">Most Common Range</div>
                </div>
                <div className="bg-slate-700/50 rounded-lg p-3">
                  <div className="text-2xl font-bold text-purple-400">11</div>
                  <div className="text-sm text-slate-400">Median Skills</div>
                </div>
                <div className="bg-slate-700/50 rounded-lg p-3">
                  <div className="text-2xl font-bold text-pink-400">59</div>
                  <div className="text-sm text-slate-400">Max Skills</div>
                </div>
              </div>
            </div>

            {/* Success Rate */}
            <div className="bg-slate-800/50 backdrop-blur rounded-xl p-6 border border-slate-700/50">
              <h2 className="text-xl font-semibold mb-4">Extraction Success Rate</h2>
              <div className="flex items-center gap-8">
                <div className="relative w-32 h-32">
                  <svg className="w-32 h-32 transform -rotate-90">
                    <circle cx="64" cy="64" r="56" fill="none" stroke="#374151" strokeWidth="12" />
                    <circle 
                      cx="64" cy="64" r="56" fill="none" stroke="#22c55e" strokeWidth="12"
                      strokeDasharray={`${(rawData.records_with_skills / rawData.total_records) * 352} 352`}
                      strokeLinecap="round"
                    />
                  </svg>
                  <div className="absolute inset-0 flex items-center justify-center">
                    <span className="text-2xl font-bold text-green-400">
                      {((rawData.records_with_skills / rawData.total_records) * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-green-500" />
                    <span>{rawData.records_with_skills.toLocaleString()} jobs with skills extracted</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-slate-500" />
                    <span>{rawData.records_no_skills.toLocaleString()} jobs with no skills found</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Insights Tab */}
        {activeTab === 'insights' && (
          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-gradient-to-br from-blue-600/20 to-purple-600/20 backdrop-blur rounded-xl p-6 border border-blue-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>🐍</span> Python Dominates
              </h3>
              <p className="text-slate-300">
                Python appears in <span className="text-blue-400 font-bold">44.6%</span> of all job postings, 
                making it the most in-demand programming language. SQL follows at 38.5%.
              </p>
            </div>

            <div className="bg-gradient-to-br from-purple-600/20 to-pink-600/20 backdrop-blur rounded-xl p-6 border border-purple-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>🤖</span> AI/ML Focus
              </h3>
              <p className="text-slate-300">
                <span className="text-purple-400 font-bold">28.7%</span> of jobs mention AI, and 27.1% require Machine Learning skills.
                Data Science appears in nearly 20% of postings.
              </p>
            </div>

            <div className="bg-gradient-to-br from-green-600/20 to-teal-600/20 backdrop-blur rounded-xl p-6 border border-green-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>☁️</span> Cloud is Essential
              </h3>
              <p className="text-slate-300">
                AWS leads with <span className="text-green-400 font-bold">27%</span>, followed by Azure (16.2%) and GCP (11.5%).
                Cloud skills are now table stakes for tech roles.
              </p>
            </div>

            <div className="bg-gradient-to-br from-orange-600/20 to-red-600/20 backdrop-blur rounded-xl p-6 border border-orange-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>💬</span> Soft Skills Matter
              </h3>
              <p className="text-slate-300">
                Communication ranks <span className="text-orange-400 font-bold">#3 overall</span> at 34.3%!
                Problem-solving (19.5%) and collaboration (17.3%) are also highly valued.
              </p>
            </div>

            <div className="bg-gradient-to-br from-cyan-600/20 to-blue-600/20 backdrop-blur rounded-xl p-6 border border-cyan-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>⚡</span> Modern Stack
              </h3>
              <p className="text-slate-300">
                React (16.7%), CI/CD (18.3%), Docker (9.2%), and Kubernetes (9.3%) show
                the industry's shift toward modern development practices.
              </p>
            </div>

            <div className="bg-gradient-to-br from-pink-600/20 to-purple-600/20 backdrop-blur rounded-xl p-6 border border-pink-500/30">
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <span>📊</span> Data Pipeline
              </h3>
              <p className="text-slate-300">
                The average job requires <span className="text-pink-400 font-bold">12.4 skills</span>.
                Your pipeline successfully extracted skills from 98.4% of job descriptions!
              </p>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="mt-8 text-center text-slate-500 text-sm">
          <p>Generated by Skills Extraction Pipeline • Analyzed {rawData.total_records.toLocaleString()} jobs • Found {rawData.unique_skills} unique skills</p>
        </div>
      </div>
    </div>
  );
}
