import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts'
import { Client } from '../contexts/DataContext'

interface ProgressChartProps {
  client: Client
}

export default function ProgressChart({ client }: ProgressChartProps) {
  // Generate mock historical data for the last 30 days
  const generateHistoricalData = () => {
    const data = []
    const baseScore = client.riskScore.overall
    const today = new Date()
    
    for (let i = 29; i >= 0; i--) {
      const date = new Date(today)
      date.setDate(date.getDate() - i)
      
      // Generate realistic score variations
      const variation = (Math.random() - 0.5) * 10
      const score = Math.max(0, Math.min(100, baseScore + variation))
      
      data.push({
        date: date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
        score: Math.round(score),
        workplace: Math.max(0, Math.min(100, client.riskScore.workplace + (Math.random() - 0.5) * 8)),
        equipment: Math.max(0, Math.min(100, client.riskScore.equipment + (Math.random() - 0.5) * 8)),
        training: Math.max(0, Math.min(100, client.riskScore.training + (Math.random() - 0.5) * 8)),
        documentation: Math.max(0, Math.min(100, client.riskScore.documentation + (Math.random() - 0.5) * 8))
      })
    }
    
    return data
  }

  const data = generateHistoricalData()

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-gray-200 rounded-lg shadow-lg">
          <p className="font-medium text-gray-900">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} style={{ color: entry.color }} className="text-sm">
              {entry.name}: {entry.value}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis 
            dataKey="date" 
            stroke="#6b7280"
            fontSize={12}
            tickLine={false}
            axisLine={false}
          />
          <YAxis 
            stroke="#6b7280"
            fontSize={12}
            tickLine={false}
            axisLine={false}
            domain={[0, 100]}
            tickFormatter={(value) => `${value}%`}
          />
          <Tooltip content={<CustomTooltip />} />
          
          {/* Overall Score Area */}
          <Area
            type="monotone"
            dataKey="score"
            stroke="#3b82f6"
            strokeWidth={3}
            fill="url(#overallGradient)"
            fillOpacity={0.3}
            name="Overall Score"
          />
          
          {/* Category Lines */}
          <Line
            type="monotone"
            dataKey="workplace"
            stroke="#ef4444"
            strokeWidth={2}
            dot={false}
            name="Workplace"
          />
          <Line
            type="monotone"
            dataKey="equipment"
            stroke="#10b981"
            strokeWidth={2}
            dot={false}
            name="Equipment"
          />
          <Line
            type="monotone"
            dataKey="training"
            stroke="#8b5cf6"
            strokeWidth={2}
            dot={false}
            name="Training"
          />
          <Line
            type="monotone"
            dataKey="documentation"
            stroke="#f59e0b"
            strokeWidth={2}
            dot={false}
            name="Documentation"
          />
          
          {/* Gradient definitions */}
          <defs>
            <linearGradient id="overallGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.1}/>
            </linearGradient>
          </defs>
        </AreaChart>
      </ResponsiveContainer>
      
      {/* Legend */}
      <div className="flex flex-wrap justify-center gap-4 mt-4">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-primary-600 rounded-full"></div>
          <span className="text-sm text-gray-600">Overall Score</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-danger-500 rounded-full"></div>
          <span className="text-sm text-gray-600">Workplace</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-success-500 rounded-full"></div>
          <span className="text-sm text-gray-600">Equipment</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-purple-500 rounded-full"></div>
          <span className="text-sm text-gray-600">Training</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-warning-500 rounded-full"></div>
          <span className="text-sm text-gray-600">Documentation</span>
        </div>
      </div>
    </div>
  )
}
