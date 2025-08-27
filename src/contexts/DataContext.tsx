import React, { createContext, useContext, useState, useEffect } from 'react'

export interface SafetyTask {
  id: string
  title: string
  description: string
  category: 'workplace' | 'equipment' | 'training' | 'documentation'
  points: number
  completed: boolean
  completedAt?: Date
  dueDate?: Date
  priority: 'low' | 'medium' | 'high'
}

export interface RiskScore {
  overall: number
  workplace: number
  equipment: number
  training: number
  documentation: number
  lastUpdated: Date
  trend: 'improving' | 'stable' | 'declining'
}

export interface Achievement {
  id: string
  title: string
  description: string
  icon: string
  unlocked: boolean
  unlockedAt?: Date
  points: number
}

export interface Client {
  id: string
  name: string
  company: string
  email: string
  riskScore: RiskScore
  safetyTasks: SafetyTask[]
  achievements: Achievement[]
  totalPoints: number
  level: number
  lastActive: Date
}

interface DataContextType {
  clients: Client[]
  currentClient: Client | null
  updateTask: (clientId: string, taskId: string, completed: boolean) => void
  getClientById: (id: string) => Client | undefined
  refreshData: () => void
}

const DataContext = createContext<DataContextType | undefined>(undefined)

// Mock data for demonstration
const generateMockData = (): Client[] => {
  const baseTasks: Omit<SafetyTask, 'completed' | 'completedAt'>[] = [
    {
      id: '1',
      title: 'Safety Training Completion',
      description: 'Complete annual safety training for all employees',
      category: 'training',
      points: 50,
      priority: 'high',
      dueDate: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000)
    },
    {
      id: '2',
      title: 'Equipment Inspection',
      description: 'Inspect all safety equipment and machinery',
      category: 'equipment',
      points: 30,
      priority: 'medium',
      dueDate: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000)
    },
    {
      id: '3',
      title: 'Emergency Exit Clearance',
      description: 'Ensure all emergency exits are clear and accessible',
      category: 'workplace',
      points: 25,
      priority: 'high'
    },
    {
      id: '4',
      title: 'Safety Documentation Review',
      description: 'Review and update safety procedures documentation',
      category: 'documentation',
      points: 40,
      priority: 'medium'
    },
    {
      id: '5',
      title: 'First Aid Kit Restocking',
      description: 'Check and restock all first aid kits',
      category: 'workplace',
      points: 20,
      priority: 'low'
    }
  ]

  const baseAchievements: Achievement[] = [
    {
      id: '1',
      title: 'Safety Champion',
      description: 'Complete 10 safety tasks',
      icon: '🏆',
      unlocked: false,
      points: 100
    },
    {
      id: '2',
      title: 'Perfect Score',
      description: 'Achieve 100% risk score',
      icon: '⭐',
      unlocked: false,
      points: 200
    },
    {
      id: '3',
      title: 'Consistency King',
      description: 'Maintain high score for 30 days',
      icon: '👑',
      unlocked: false,
      points: 150
    }
  ]

  return [
    {
      id: '1',
      name: 'John Smith',
      company: 'Acme Corporation',
      email: 'john@acmecorp.com',
      riskScore: {
        overall: 85,
        workplace: 90,
        equipment: 80,
        training: 85,
        documentation: 85,
        lastUpdated: new Date(),
        trend: 'improving'
      },
      safetyTasks: baseTasks.map(task => ({
        ...task,
        completed: Math.random() > 0.6,
        completedAt: Math.random() > 0.6 ? new Date() : undefined
      })),
      achievements: baseAchievements.map(achievement => ({
        ...achievement,
        unlocked: Math.random() > 0.7,
        unlockedAt: Math.random() > 0.7 ? new Date() : undefined
      })),
      totalPoints: 1250,
      level: 8,
      lastActive: new Date()
    },
    {
      id: '2',
      name: 'Sarah Johnson',
      company: 'TechStart Inc',
      email: 'sarah@techstart.com',
      riskScore: {
        overall: 72,
        workplace: 75,
        equipment: 70,
        training: 80,
        documentation: 65,
        lastUpdated: new Date(),
        trend: 'stable'
      },
      safetyTasks: baseTasks.map(task => ({
        ...task,
        completed: Math.random() > 0.5,
        completedAt: Math.random() > 0.5 ? new Date() : undefined
      })),
      achievements: baseAchievements.map(achievement => ({
        ...achievement,
        unlocked: Math.random() > 0.8,
        unlockedAt: Math.random() > 0.8 ? new Date() : undefined
      })),
      totalPoints: 890,
      level: 6,
      lastActive: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
    },
    {
      id: '3',
      name: 'Mike Wilson',
      company: 'BuildRight Construction',
      email: 'mike@buildright.com',
      riskScore: {
        overall: 95,
        workplace: 95,
        equipment: 90,
        training: 100,
        documentation: 95,
        lastUpdated: new Date(),
        trend: 'improving'
      },
      safetyTasks: baseTasks.map(task => ({
        ...task,
        completed: Math.random() > 0.3,
        completedAt: Math.random() > 0.3 ? new Date() : undefined
      })),
      achievements: baseAchievements.map(achievement => ({
        ...achievement,
        unlocked: Math.random() > 0.4,
        unlockedAt: Math.random() > 0.4 ? new Date() : undefined
      })),
      totalPoints: 2100,
      level: 12,
      lastActive: new Date()
    }
  ]
}

export function DataProvider({ children }: { children: React.ReactNode }) {
  const [clients, setClients] = useState<Client[]>([])
  const [currentClient, setCurrentClient] = useState<Client | null>(null)

  useEffect(() => {
    setClients(generateMockData())
  }, [])

  const updateTask = (clientId: string, taskId: string, completed: boolean) => {
    setClients(prevClients => 
      prevClients.map(client => {
        if (client.id === clientId) {
          const updatedTasks = client.safetyTasks.map(task => {
            if (task.id === taskId) {
              return {
                ...task,
                completed,
                completedAt: completed ? new Date() : undefined
              }
            }
            return task
          })

          // Recalculate risk score based on completed tasks
          const completedTasks = updatedTasks.filter(task => task.completed)
          const totalTasks = updatedTasks.length
          const completionRate = (completedTasks.length / totalTasks) * 100

          const newRiskScore = {
            ...client.riskScore,
            overall: Math.min(100, Math.max(0, completionRate + (Math.random() - 0.5) * 10)),
            lastUpdated: new Date()
          }

          return {
            ...client,
            safetyTasks: updatedTasks,
            riskScore: newRiskScore,
            totalPoints: client.totalPoints + (completed ? 10 : -5)
          }
        }
        return client
      })
    )
  }

  const getClientById = (id: string) => {
    return clients.find(client => client.id === id)
  }

  const refreshData = () => {
    setClients(generateMockData())
  }

  const value = {
    clients,
    currentClient,
    updateTask,
    getClientById,
    refreshData
  }

  return (
    <DataContext.Provider value={value}>
      {children}
    </DataContext.Provider>
  )
}

export function useData() {
  const context = useContext(DataContext)
  if (context === undefined) {
    throw new Error('useData must be used within a DataProvider')
  }
  return context
}
