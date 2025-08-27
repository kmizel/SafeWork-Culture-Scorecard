import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  CheckCircle, 
  Circle, 
  AlertTriangle, 
  Calendar, 
  Star,
  Clock,
  Award
} from 'lucide-react'
import { Client, SafetyTask } from '../contexts/DataContext'
import { useData } from '../contexts/DataContext'
import { useAuth } from '../contexts/AuthContext'

interface SafetyTasksListProps {
  client: Client
}

export default function SafetyTasksList({ client }: SafetyTasksListProps) {
  const { updateTask } = useData()
  const { user } = useAuth()
  const [filter, setFilter] = useState<'all' | 'pending' | 'completed'>('all')
  const [sortBy, setSortBy] = useState<'priority' | 'dueDate' | 'points'>('priority')

  const handleTaskToggle = (taskId: string, completed: boolean) => {
    if (user) {
      updateTask(user.id, taskId, completed)
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'text-danger-600 bg-danger-50 border-danger-200'
      case 'medium':
        return 'text-warning-600 bg-warning-50 border-warning-200'
      case 'low':
        return 'text-success-600 bg-success-50 border-success-200'
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200'
    }
  }

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'workplace':
        return '🏢'
      case 'equipment':
        return '🔧'
      case 'training':
        return '📚'
      case 'documentation':
        return '📋'
      default:
        return '📝'
    }
  }

  const filteredTasks = client.safetyTasks.filter(task => {
    if (filter === 'pending') return !task.completed
    if (filter === 'completed') return task.completed
    return true
  })

  const sortedTasks = [...filteredTasks].sort((a, b) => {
    switch (sortBy) {
      case 'priority':
        const priorityOrder = { high: 3, medium: 2, low: 1 }
        return priorityOrder[b.priority] - priorityOrder[a.priority]
      case 'dueDate':
        if (!a.dueDate && !b.dueDate) return 0
        if (!a.dueDate) return 1
        if (!b.dueDate) return -1
        return new Date(a.dueDate).getTime() - new Date(b.dueDate).getTime()
      case 'points':
        return b.points - a.points
      default:
        return 0
    }
  })

  const completedTasks = client.safetyTasks.filter(task => task.completed).length
  const totalTasks = client.safetyTasks.length
  const completionRate = Math.round((completedTasks / totalTasks) * 100)

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Safety Tasks</h3>
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-600">{completedTasks}/{totalTasks}</span>
          <div className="w-16 bg-gray-200 rounded-full h-2">
            <div
              className="bg-success-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${completionRate}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* Filters and Sort */}
      <div className="flex flex-wrap gap-2 mb-6">
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value as any)}
          className="px-3 py-1 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          <option value="all">All Tasks</option>
          <option value="pending">Pending</option>
          <option value="completed">Completed</option>
        </select>
        
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value as any)}
          className="px-3 py-1 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          <option value="priority">Sort by Priority</option>
          <option value="dueDate">Sort by Due Date</option>
          <option value="points">Sort by Points</option>
        </select>
      </div>

      {/* Tasks List */}
      <div className="space-y-3">
        <AnimatePresence>
          {sortedTasks.map((task, index) => (
            <motion.div
              key={task.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.2, delay: index * 0.05 }}
              className={`p-4 border rounded-lg transition-all duration-200 ${
                task.completed 
                  ? 'bg-success-50 border-success-200' 
                  : 'bg-white border-gray-200 hover:border-primary-300'
              }`}
            >
              <div className="flex items-start space-x-3">
                <button
                  onClick={() => handleTaskToggle(task.id, !task.completed)}
                  className={`mt-1 p-1 rounded-full transition-colors ${
                    task.completed 
                      ? 'text-success-600 hover:text-success-700' 
                      : 'text-gray-400 hover:text-primary-600'
                  }`}
                >
                  {task.completed ? (
                    <CheckCircle className="h-5 w-5" />
                  ) : (
                    <Circle className="h-5 w-5" />
                  )}
                </button>

                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className={`font-medium ${
                        task.completed ? 'text-success-700 line-through' : 'text-gray-900'
                      }`}>
                        {task.title}
                      </h4>
                      <p className={`text-sm mt-1 ${
                        task.completed ? 'text-success-600' : 'text-gray-600'
                      }`}>
                        {task.description}
                      </p>
                    </div>
                    
                    <div className="flex items-center space-x-2 ml-4">
                      <div className="flex items-center space-x-1">
                        <Star className="h-4 w-4 text-warning-500" />
                        <span className="text-sm font-medium text-gray-900">{task.points}</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-4 mt-3">
                    <div className="flex items-center space-x-1">
                      <span className="text-lg">{getCategoryIcon(task.category)}</span>
                      <span className="text-xs text-gray-600 capitalize">{task.category}</span>
                    </div>
                    
                    <span className={`text-xs px-2 py-1 rounded-full border ${getPriorityColor(task.priority)}`}>
                      {task.priority} priority
                    </span>

                    {task.dueDate && (
                      <div className="flex items-center space-x-1">
                        <Calendar className="h-3 w-3 text-gray-400" />
                        <span className="text-xs text-gray-600">
                          Due: {new Date(task.dueDate).toLocaleDateString()}
                        </span>
                      </div>
                    )}

                    {task.completedAt && (
                      <div className="flex items-center space-x-1">
                        <Clock className="h-3 w-3 text-success-500" />
                        <span className="text-xs text-success-600">
                          Completed: {new Date(task.completedAt).toLocaleDateString()}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {sortedTasks.length === 0 && (
          <div className="text-center py-8">
            <Award className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">
              {filter === 'completed' 
                ? 'No completed tasks yet. Start working on your safety goals!' 
                : 'No tasks found. Great job staying on top of everything!'}
            </p>
          </div>
        )}
      </div>

      {/* Progress Summary */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-600">Overall Progress</p>
            <p className="text-lg font-semibold text-gray-900">{completionRate}% Complete</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600">Points Earned</p>
            <p className="text-lg font-semibold text-warning-600">
              {client.safetyTasks
                .filter(task => task.completed)
                .reduce((sum, task) => sum + task.points, 0)} pts
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
