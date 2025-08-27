import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, Minus, Target } from 'lucide-react'
import { Client } from '../contexts/DataContext'

interface RiskScoreCardProps {
  client: Client
}

export default function RiskScoreCard({ client }: RiskScoreCardProps) {
  const { riskScore } = client

  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-success-600'
    if (score >= 75) return 'text-primary-600'
    if (score >= 60) return 'text-warning-600'
    return 'text-danger-600'
  }

  const getScoreBgColor = (score: number) => {
    if (score >= 90) return 'bg-success-50'
    if (score >= 75) return 'bg-primary-50'
    if (score >= 60) return 'bg-warning-50'
    return 'bg-danger-50'
  }

  const getScoreBorderColor = (score: number) => {
    if (score >= 90) return 'border-success-200'
    if (score >= 75) return 'border-primary-200'
    if (score >= 60) return 'border-warning-200'
    return 'border-danger-200'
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

  const getScoreLabel = (score: number) => {
    if (score >= 90) return 'Excellent'
    if (score >= 75) return 'Good'
    if (score >= 60) return 'Fair'
    return 'Poor'
  }

  const categories = [
    { name: 'Workplace', score: riskScore.workplace, color: 'bg-blue-500' },
    { name: 'Equipment', score: riskScore.equipment, color: 'bg-green-500' },
    { name: 'Training', score: riskScore.training, color: 'bg-purple-500' },
    { name: 'Documentation', score: riskScore.documentation, color: 'bg-orange-500' }
  ]

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Risk Score Overview</h3>
        <div className="flex items-center space-x-2">
          {getTrendIcon(riskScore.trend)}
          <span className="text-sm text-gray-600 capitalize">{riskScore.trend}</span>
        </div>
      </div>

      {/* Main Score Display */}
      <div className="text-center mb-8">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.5 }}
          className={`inline-flex items-center justify-center w-32 h-32 rounded-full ${getScoreBgColor(riskScore.overall)} ${getScoreBorderColor(riskScore.overall)} border-4`}
        >
          <div className="text-center">
            <div className={`text-3xl font-bold ${getScoreColor(riskScore.overall)}`}>
              {Math.round(riskScore.overall)}
            </div>
            <div className="text-sm text-gray-600">out of 100</div>
          </div>
        </motion.div>
        
        <div className="mt-4">
          <div className={`text-lg font-semibold ${getScoreColor(riskScore.overall)}`}>
            {getScoreLabel(riskScore.overall)}
          </div>
          <p className="text-sm text-gray-600 mt-1">
            Last updated: {riskScore.lastUpdated.toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* Category Breakdown */}
      <div className="space-y-4">
        <h4 className="font-medium text-gray-900">Category Breakdown</h4>
        {categories.map((category, index) => (
          <motion.div
            key={category.name}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
          >
            <div className="flex items-center space-x-3">
              <div className={`w-3 h-3 rounded-full ${category.color}`}></div>
              <span className="font-medium text-gray-900">{category.name}</span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-24 bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${getScoreColor(category.score).replace('text-', 'bg-')}`}
                  style={{ width: `${category.score}%` }}
                ></div>
              </div>
              <span className={`font-semibold ${getScoreColor(category.score)}`}>
                {Math.round(category.score)}
              </span>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Target className="h-5 w-5 text-primary-600" />
            <span className="text-sm text-gray-600">Target Score: 90+</span>
          </div>
          <div className="text-sm text-gray-600">
            {riskScore.overall >= 90 ? (
              <span className="text-success-600 font-medium">🎉 Target achieved!</span>
            ) : (
              <span>Need {90 - Math.round(riskScore.overall)} more points</span>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
