import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Alert, AlertDescription } from '@/components/ui/alert.jsx'
import { Building2, Users, Vote, DollarSign, Shield, Brain, Home, LogOut, Gift, Phone, Crown } from 'lucide-react'
import SorteioModule from './components/SorteioModule'
import AssembleiasModule from './components/AssembleiasModule'
import CondominiosModule from './components/CondominiosModule'
import MoradoresModule from './components/MoradoresModule'
import FinanceiroModule from './components/FinanceiroModule'
import ChamadosModule from './components/ChamadosModule'
import SegurancaModule from './components/SegurancaModule'
import IAAdvisorModule from './components/IAAdvisorModule'
import AdminMasterModule from './components/AdminMasterModule'
import FAQPage from './components/FAQPage'
import './App.css'

// Login Component
function Login({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      const response = await fetch('http://localhost:8000/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email,
          senha: password
        })
      })

      if (response.ok) {
        const data = await response.json()
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('user', JSON.stringify(data.user))
        onLogin(data.user)
      } else {
        const errorData = await response.json()
        setError(errorData.detail || 'Erro ao fazer login')
      }
    } catch (err) {
      setError('Erro de conexão com o servidor')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <CardTitle className="text-2xl font-bold text-blue-600">Movaly</CardTitle>
          <CardDescription>Sistema de Governança Condominial</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="seu@email.com"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Senha</Label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="••••••••"
              />
            </div>
            {error && (
              <Alert variant="destructive">
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? 'Entrando...' : 'Entrar'}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}

// Dashboard Component
function Dashboard({ user, onLogout }) {
  const [currentModule, setCurrentModule] = useState(null)
  
  const modules = [
    {
      title: 'Condomínios',
      description: 'Gerenciar condomínios e unidades',
      icon: Building2,
      color: 'bg-blue-500',
      path: '/condominios'
    },
    {
      title: 'Moradores',
      description: 'Cadastro e gestão de moradores',
      icon: Users,
      color: 'bg-green-500',
      path: '/moradores'
    },
    {
      title: 'Sorteios',
      description: 'Sorteios de vagas e áreas comuns',
      icon: Gift,
      color: 'bg-purple-500',
      path: '/sorteios'
    },
    {
      title: 'Assembleias',
      description: 'Votações e assembleias online',
      icon: Vote,
      color: 'bg-orange-500',
      path: '/assembleias'
    },
    {
      title: 'Chamados',
      description: 'Gestão de manutenção por QR Code',
      icon: Phone,
      color: 'bg-cyan-500',
      path: '/chamados'
    },
    {
      title: 'Financeiro',
      description: 'Gestão financeira e boletos',
      icon: DollarSign,
      color: 'bg-emerald-500',
      path: '/financeiro'
    },
    {
      title: 'Segurança',
      description: 'Controle de acesso e monitoramento',
      icon: Shield,
      color: 'bg-red-500',
      path: '/seguranca'
    },
    {
      title: 'IA Advisor',
      description: 'Sugestões inteligentes de melhoria',
      icon: Brain,
      color: 'bg-indigo-500',
      path: '/ia-advisor'
    },
    {
      title: 'Admin Master',
      description: 'Painel estratégico executivo',
      icon: Crown,
      color: 'bg-yellow-500',
      path: '/admin-master'
    }
  ]

  // If a module is selected, render it
  if (currentModule) {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center space-x-3">
                <button
                  onClick={() => setCurrentModule(null)}
                  className="text-blue-600 hover:text-blue-800 mr-2"
                >
                  ← Dashboard
                </button>
                <Home className="h-8 w-8 text-blue-600" />
                <h1 className="text-xl font-bold text-gray-900">Movaly</h1>
              </div>
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setCurrentModule('faq')}
                  className="text-sm text-blue-600 hover:text-blue-800"
                >
                  📚 FAQ
                </button>
                <span className="text-sm text-gray-600">
                  Olá, {user.nome} ({user.perfil})
                </span>
                <Button variant="outline" size="sm" onClick={onLogout}>
                  <LogOut className="h-4 w-4 mr-2" />
                  Sair
                </Button>
              </div>
            </div>
          </div>
        </header>

        {/* Module Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {currentModule === 'sorteios' ? (
            <SorteioModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'assembleias' ? (
            <AssembleiasModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'condominios' ? (
            <CondominiosModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'moradores' ? (
            <MoradoresModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'chamados' ? (
            <ChamadosModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'financeiro' ? (
            <FinanceiroModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'seguranca' ? (
            <SegurancaModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'ia-advisor' ? (
            <IAAdvisorModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'admin-master' ? (
            <AdminMasterModule user={user} onBack={() => setCurrentModule(null)} />
          ) : currentModule === 'faq' ? (
            <FAQPage user={user} onBack={() => setCurrentModule(null)} />
          ) : (
            <div className="text-center py-12">
              <h3 className="text-lg font-medium text-gray-900 mb-2">Módulo em Desenvolvimento</h3>
              <p className="text-gray-500 mb-4">Este módulo será implementado em breve</p>
              <Button onClick={() => setCurrentModule(null)}>
                Voltar ao Dashboard
              </Button>
            </div>
          )}
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <Home className="h-8 w-8 text-blue-600" />
              <h1 className="text-xl font-bold text-gray-900">Movaly</h1>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setCurrentModule('faq')}
                className="text-sm text-blue-600 hover:text-blue-800"
              >
                📚 FAQ
              </button>
              <span className="text-sm text-gray-600">
                Olá, {user.nome} ({user.perfil})
              </span>
              <Button variant="outline" size="sm" onClick={onLogout}>
                <LogOut className="h-4 w-4 mr-2" />
                Sair
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Dashboard</h2>
          <p className="text-gray-600">Selecione um módulo para começar</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {modules.map((module, index) => (
            <Card key={index} className="hover:shadow-lg transition-shadow cursor-pointer" onClick={() => setCurrentModule(module.path.replace('/', ''))}>
              <CardHeader>
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${module.color}`}>
                    <module.icon className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <CardTitle className="text-lg">{module.title}</CardTitle>
                    <CardDescription>{module.description}</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <Button variant="outline" className="w-full">
                  Acessar Módulo
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Quick Stats */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center">
                <Building2 className="h-8 w-8 text-blue-600" />
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Condomínios</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center">
                <Users className="h-8 w-8 text-green-600" />
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Moradores</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center">
                <Vote className="h-8 w-8 text-purple-600" />
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Sorteios Ativos</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center">
                <DollarSign className="h-8 w-8 text-emerald-600" />
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Reservas do Mês</p>
                  <p className="text-2xl font-bold text-gray-900">0</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}

// Main App Component
function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check if user is already logged in
    const token = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')
    
    if (token && savedUser) {
      setUser(JSON.parse(savedUser))
    }
    
    setLoading(false)
  }, [])

  const handleLogin = (userData) => {
    setUser(userData)
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Carregando...</p>
        </div>
      </div>
    )
  }

  return (
    <Router>
      <div className="App">
        {!user ? (
          <Login onLogin={handleLogin} />
        ) : (
          <Dashboard user={user} onLogout={handleLogout} />
        )}
      </div>
    </Router>
  )
}

export default App
