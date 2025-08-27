import React, { createContext, useContext, useState, useEffect } from 'react'

interface User {
  id: string
  name: string
  email: string
  company: string
  isAdmin: boolean
}

interface AuthContextType {
  user: User | null
  isAdmin: boolean
  login: (email: string, password: string) => Promise<boolean>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)

  // Mock authentication - in real app, this would connect to your backend
  const login = async (email: string, password: string): Promise<boolean> => {
    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 1000))

    // Mock users for demonstration
    const mockUsers = [
      {
        id: '1',
        name: 'John Smith',
        email: 'john@acmecorp.com',
        company: 'Acme Corporation',
        isAdmin: false
      },
      {
        id: '2',
        name: 'Sarah Johnson',
        email: 'sarah@techstart.com',
        company: 'TechStart Inc',
        isAdmin: false
      },
      {
        id: '3',
        name: 'Mike Wilson',
        email: 'mike@buildright.com',
        company: 'BuildRight Construction',
        isAdmin: false
      },
      {
        id: 'admin',
        name: 'Admin User',
        email: 'admin@insurance.com',
        company: 'Insurance Carrier',
        isAdmin: true
      }
    ]

    const foundUser = mockUsers.find(u => u.email === email)
    
    if (foundUser && (password === 'password' || foundUser.isAdmin)) {
      setUser(foundUser)
      localStorage.setItem('user', JSON.stringify(foundUser))
      return true
    }
    
    return false
  }

  const logout = () => {
    setUser(null)
    localStorage.removeItem('user')
  }

  useEffect(() => {
    const savedUser = localStorage.getItem('user')
    if (savedUser) {
      setUser(JSON.parse(savedUser))
    }
  }, [])

  const value = {
    user,
    isAdmin: user?.isAdmin || false,
    login,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
