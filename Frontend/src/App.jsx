import { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { Navbar } from './components/common/Navbar'
import { LoadingScreen } from './components/common/LoadingScreen'
import { Hero, Problem, Solution, Architecture, Features, Comparison, Footer } from './components/landing/LandingComponents'
import Dashboard from './components/dashboard/Dashboard'
import { useScrollReveal } from './hooks/useScrollReveal'
import './App.css'

function LandingPage() {
  useScrollReveal()

  return (
    <motion.main
      className="landing"
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -15 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
    >
      <Hero />
      <Problem />
      <Solution />
      <Architecture />
      <Features />
      <Comparison />
      <Footer />
    </motion.main>
  )
}

function DashboardPage() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.98 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
    >
      <Dashboard />
    </motion.div>
  )
}

function AnimatedRoutes() {
  const location = useLocation()

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="*" element={<LandingPage />} />
      </Routes>
    </AnimatePresence>
  )
}

export default function App() {
  const [loading, setLoading] = useState(true)

  return (
    <Router>
      <div className="app">
        {loading && <LoadingScreen onFinished={() => setLoading(false)} />}
        <Navbar />
        <AnimatedRoutes />
      </div>
    </Router>
  )
}
