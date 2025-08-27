import { motion } from 'framer-motion'
import { Trophy, Lock, Star, Award, Target } from 'lucide-react'
import { Client } from '../contexts/DataContext'

interface AchievementsPanelProps {
  client: Client
}

export default function AchievementsPanel({ client }: AchievementsPanelProps) {
  const { achievements } = client
  const unlockedAchievements = achievements.filter(a => a.unlocked)
  const lockedAchievements = achievements.filter(a => !a.unlocked)

  const getAchievementColor = (unlocked: boolean) => {
    return unlocked 
      ? 'bg-gradient-to-br from-warning-50 to-warning-100 border-warning-200' 
      : 'bg-gray-50 border-gray-200'
  }

  const getAchievementTextColor = (unlocked: boolean) => {
    return unlocked ? 'text-warning-700' : 'text-gray-500'
  }

  const getAchievementIconColor = (unlocked: boolean) => {
    return unlocked ? 'text-warning-600' : 'text-gray-400'
  }

  const totalPoints = achievements.reduce((sum, achievement) => {
    return sum + (achievement.unlocked ? achievement.points : 0)
  }, 0)

  const nextLevel = Math.floor(client.totalPoints / 100) + 1
  const progressToNextLevel = client.totalPoints % 100

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Achievements & Progress</h3>
        <div className="flex items-center space-x-2">
          <Trophy className="h-5 w-5 text-warning-600" />
          <span className="text-sm font-medium text-gray-900">
            {unlockedAchievements.length}/{achievements.length}
          </span>
        </div>
      </div>

      {/* Level Progress */}
      <div className="mb-6 p-4 bg-gradient-to-r from-primary-50 to-primary-100 rounded-lg border border-primary-200">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            <Star className="h-5 w-5 text-primary-600" />
            <span className="font-semibold text-primary-900">Level {client.level}</span>
          </div>
          <span className="text-sm text-primary-700">{client.totalPoints} points</span>
        </div>
        
        <div className="w-full bg-primary-200 rounded-full h-2 mb-2">
          <div
            className="bg-primary-600 h-2 rounded-full transition-all duration-500"
            style={{ width: `${progressToNextLevel}%` }}
          ></div>
        </div>
        
        <p className="text-xs text-primary-700">
          {100 - progressToNextLevel} points to Level {nextLevel}
        </p>
      </div>

      {/* Unlocked Achievements */}
      {unlockedAchievements.length > 0 && (
        <div className="mb-6">
          <h4 className="text-sm font-medium text-gray-900 mb-3">Unlocked Achievements</h4>
          <div className="space-y-3">
            {unlockedAchievements.map((achievement, index) => (
              <motion.div
                key={achievement.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className={`p-4 rounded-lg border ${getAchievementColor(true)}`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-full bg-warning-100 ${getAchievementIconColor(true)}`}>
                    <span className="text-xl">{achievement.icon}</span>
                  </div>
                  <div className="flex-1">
                    <h5 className={`font-medium ${getAchievementTextColor(true)}`}>
                      {achievement.title}
                    </h5>
                    <p className="text-sm text-warning-600 mt-1">
                      {achievement.description}
                    </p>
                    {achievement.unlockedAt && (
                      <p className="text-xs text-warning-500 mt-1">
                        Unlocked: {new Date(achievement.unlockedAt).toLocaleDateString()}
                      </p>
                    )}
                  </div>
                  <div className="flex items-center space-x-1">
                    <Star className="h-4 w-4 text-warning-500" />
                    <span className="text-sm font-medium text-warning-700">
                      +{achievement.points}
                    </span>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Locked Achievements */}
      {lockedAchievements.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-gray-900 mb-3">Locked Achievements</h4>
          <div className="space-y-3">
            {lockedAchievements.map((achievement, index) => (
              <motion.div
                key={achievement.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className={`p-4 rounded-lg border ${getAchievementColor(false)}`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-full bg-gray-100 ${getAchievementIconColor(false)}`}>
                    <Lock className="h-5 w-5" />
                  </div>
                  <div className="flex-1">
                    <h5 className={`font-medium ${getAchievementTextColor(false)}`}>
                      {achievement.title}
                    </h5>
                    <p className="text-sm text-gray-500 mt-1">
                      {achievement.description}
                    </p>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Star className="h-4 w-4 text-gray-400" />
                    <span className="text-sm font-medium text-gray-500">
                      {achievement.points}
                    </span>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Achievement Summary */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <div className="grid grid-cols-2 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-warning-600">{totalPoints}</div>
            <div className="text-xs text-gray-600">Total Achievement Points</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-primary-600">
              {Math.round((unlockedAchievements.length / achievements.length) * 100)}%
            </div>
            <div className="text-xs text-gray-600">Achievement Rate</div>
          </div>
        </div>
      </div>

      {/* Motivation Message */}
      {lockedAchievements.length > 0 && (
        <div className="mt-4 p-3 bg-primary-50 rounded-lg border border-primary-200">
          <div className="flex items-center space-x-2">
            <Target className="h-4 w-4 text-primary-600" />
            <p className="text-sm text-primary-700">
              Complete more safety tasks to unlock {lockedAchievements.length} more achievements!
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
