import { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useData } from '../contexts/DataContext'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  TrendingDown, 
  Minus, 
  Trophy, 
  Target, 
  CheckCircle, 
  Circle, 
  AlertTriangle,
  Calendar,
  Star,
  Award,
  LogOut,
  RefreshCw
} from 'lucide-react'
import RiskScoreCard from './RiskScoreCard'
import SafetyTasksList from './SafetyTasksList'
import AchievementsPanel from './AchievementsPanel'
import ProgressChart from './ProgressChart'

export default function ClientDashboard() {
  const { user, logout } = useAuth()
  const { clients, getClientById, refreshData } = useData()
  const [client, setClient] = useState(getClientById(user?.id || ''))

  useEffect(() => {
    if (user) {
      setClient(getClientById(user.id))
    }
  }, [user, clients, getClientById])

  if (!client) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your dashboard...</p>
        </div>
      </div>
    )
  }

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'score-excellent'
    if (score >= 75) return 'score-good'
    if (score >= 60) return 'score-warning'
    return 'score-danger'
  }

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'improving':
        return <TrendingUp className="h-5 w-5 text-success-600" />
      case 'declining':
        return <TrendingDown className="h-5 w-5 text-danger-600" />
      default:
        return <Minus className="h-5 w-5 text-gray-600" />
    }
  }

  const completedTasks = client.safetyTasks.filter(task => task.completed).length
  const totalTasks = client.safetyTasks.length
  const completionRate = Math.round((completedTasks / totalTasks) * 100)

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <div className="h-10 w-10 bg-primary-600 rounded-lg flex items-center justify-center">
                <Target className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold text-gray-900">ScoreCard</h1>
                <p className="text-sm text-gray-600">Risk Management Dashboard</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{client.name}</p>
                <p className="text-xs text-gray-600">{client.company}</p>
              </div>
              <div className="flex items-center space-x-2">
                <button
                  onClick={refreshData}
                  className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <RefreshCw className="h-5 w-5" />
                </button>
                <button
                  onClick={logout}
                  className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <LogOut className="h-5 w-5" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="space-y-8"
        >
          {/* Welcome Section */}
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">
                  Welcome back, {client.name.split(' ')[0]}! 👋
                </h2>
                <p className="text-gray-600 mt-1">
                  Keep up the great work on your safety initiatives
                </p>
              </div>
              <div className="flex items-center space-x-2">
                <Star className="h-5 w-5 text-warning-500" />
                <span className="text-lg font-semibold text-gray-900">
                  Level {client.level}
                </span>
              </div>
            </div>
          </div>

          {/* Risk Score Overview */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <RiskScoreCard client={client} />
            </div>
            
            {/* Quick Stats */}
            <div className="space-y-6">
              <div className="card">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Stats</h3>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Total Points</span>
                    <span className="font-semibold text-gray-900">{client.totalPoints}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Tasks Completed</span>
                    <span className="font-semibold text-gray-900">
                      {completedTasks}/{totalTasks}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Completion Rate</span>
                    <span className="font-semibold text-gray-900">{completionRate}%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Achievements</span>
                    <span className="font-semibold text-gray-900">
                      {client.achievements.filter(a => a.unlocked).length}/{client.achievements.length}
                    </span>
                  </div>
                </div>
              </div>

              {/* Recent Activity */}
              <div className="card">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
                <div className="space-y-3">
                  {client.safetyTasks
                    .filter(task => task.completedAt)
                    .sort((a, b) => new Date(b.completedAt!).getTime() - new Date(a.completedAt!).getTime())
                    .slice(0, 3)
                    .map(task => (
                      <div key={task.id} className="flex items-center space-x-3">
                        <CheckCircle className="h-4 w-4 text-success-600 flex-shrink-0" />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-gray-900 truncate">
                            {task.title}
                          </p>
                          <p className="text-xs text-gray-500">
                            {new Date(task.completedAt!).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            </div>
          </div>

          {/* Progress Chart */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Progress Over Time</h3>
            <ProgressChart client={client} />
          </div>

          {/* Safety Tasks and Achievements */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <SafetyTasksList client={client} />
            <AchievementsPanel client={client} />
          </div>
        </motion.div>
      </div>
    </div>
  )
}
