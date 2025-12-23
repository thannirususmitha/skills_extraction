# Skills Analytics Dashboard

React-based analytics dashboard for visualizing skills extraction results.

## Components

- **skills_analytics_dashboard.jsx** - Main analytics dashboard with 4 tabs:
  - Overview: Key metrics and summary statistics
  - Skills Distribution: Top skills visualization
  - Category Analysis: Skills by category breakdown
  - Trends: Skill frequency trends

- **skills_dashboard.jsx** - Alternative simpler dashboard

## Usage

These are standalone React components that can be:

1. **Used in Claude Artifacts** - Copy/paste into Claude for instant visualization
2. **Integrated into React app** - Import as components
3. **Used with Create React App** - Add to your React project

## Dependencies

```json
{
  "dependencies": {
    "react": "^18.0.0",
    "recharts": "^2.0.0",
    "lucide-react": "^0.263.1"
  }
}
```

## Quick Start

### Option 1: Claude Artifact
Simply paste the JSX content into Claude and ask to render it with sample data.

### Option 2: React Project
```bash
# Create new React app
npx create-react-app skills-dashboard
cd skills-dashboard

# Install dependencies
npm install recharts lucide-react

# Copy dashboard file to src/
cp skills_analytics_dashboard.jsx src/Dashboard.jsx

# Import in App.js
```

```jsx
// src/App.js
import Dashboard from './Dashboard';

function App() {
  return <Dashboard data={yourExtractedData} />;
}
```

## Data Format

The dashboard expects data in this format:

```javascript
const data = {
  summary: {
    total_records: 7866,
    total_skills: 95038,
    unique_skills: 409,
    avg_skills_per_record: 12.1
  },
  top_skills: [
    { skill: "Python", count: 2500, percentage: 31.8 },
    { skill: "SQL", count: 2100, percentage: 26.7 },
    // ...
  ],
  categories: [
    { category: "Programming", count: 15000 },
    { category: "Cloud", count: 8000 },
    // ...
  ]
};
```

## Customization

Edit the JSX files to:
- Change color schemes
- Add/remove tabs
- Modify chart types
- Add export functionality
