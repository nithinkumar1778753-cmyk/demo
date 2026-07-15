import React from 'react'
import Layout from './components/Layout'
import LogInteractionScreen from './components/LogInteractionScreen'

/**
 * Main App component.
 * Wraps the application with Layout and renders the Log Interaction Screen.
 */
const App: React.FC = () => {
  return (
    <Layout>
      <LogInteractionScreen />
    </Layout>
  )
}

export default App
