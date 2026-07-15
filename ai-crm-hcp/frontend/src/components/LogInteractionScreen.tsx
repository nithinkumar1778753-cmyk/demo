import React, { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { FileText, MessageSquare, Send, Loader2, AlertCircle, CheckCircle, Bot } from 'lucide-react'
import { RootState, AppDispatch } from '../store/store'
import { setMode, sendMessageToAgent, submitStructuredForm, clearError, fetchInteractions } from '../features/interactionSlice'
import StructuredForm from './StructuredForm'
import ChatInterface from './ChatInterface'

/**
 * Main Log Interaction Screen component.
 * Provides tab switching between structured form and conversational chat modes.
 */
const LogInteractionScreen: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>()
  const { mode, loading, error, interactions } = useSelector((state: RootState) => state.interaction)
  const [showSuccess, setShowSuccess] = useState(false)

  // Handle mode switch
  const handleModeSwitch = (newMode: 'form' | 'chat') => {
    dispatch(setMode(newMode))
    dispatch(clearError())
  }

  // Handle successful form submission
  const handleFormSubmit = async (data: any) => {
    try {
      await dispatch(submitStructuredForm(data)).unwrap()
      setShowSuccess(true)
      setTimeout(() => setShowSuccess(false), 3000)
      // Refresh interactions list
      dispatch(fetchInteractions())
    } catch (err) {
      console.error('Form submission failed:', err)
    }
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="bg-white rounded-xl shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Log HCP Interaction</h2>
        <p className="text-gray-600">
          Record your interaction with Healthcare Professionals using either our structured form or AI-powered chat assistant.
        </p>
      </div>

      {/* Mode Switcher Tabs */}
      <div className="flex space-x-2 bg-white rounded-lg p-1 shadow-sm w-fit">
        <button
          onClick={() => handleModeSwitch('form')}
          className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-all duration-200 ${
            mode === 'form'
              ? 'bg-blue-600 text-white shadow-md'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          <FileText className="h-4 w-4" />
          <span className="font-medium">Structured Form</span>
        </button>
        <button
          onClick={() => handleModeSwitch('chat')}
          className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-all duration-200 ${
            mode === 'chat'
              ? 'bg-blue-600 text-white shadow-md'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          <MessageSquare className="h-4 w-4" />
          <span className="font-medium">AI Chat Assistant</span>
        </button>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start space-x-3">
          <AlertCircle className="h-5 w-5 text-red-500 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
          <button onClick={() => dispatch(clearError())} className="text-red-500 hover:text-red-700">
            ×
          </button>
        </div>
      )}

      {/* Success Notification */}
      {showSuccess && (
        <div className="fixed top-4 right-4 bg-green-50 border border-green-200 rounded-lg p-4 flex items-center space-x-3 shadow-lg animate-in slide-in-from-right">
          <CheckCircle className="h-5 w-5 text-green-500" />
          <span className="text-green-800 font-medium">Interaction logged successfully!</span>
        </div>
      )}

      {/* Loading Overlay */}
      {loading && (
        <div className="fixed inset-0 bg-black/20 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 shadow-xl flex items-center space-x-4">
            <Loader2 className="h-8 w-8 text-blue-600 animate-spin" />
            <span className="text-lg font-medium text-gray-900">Processing...</span>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Form or Chat */}
        <div className="lg:col-span-2">
          {mode === 'form' ? (
            <StructuredForm onSubmit={handleFormSubmit} />
          ) : (
            <ChatInterface />
          )}
        </div>

        {/* Right Column - Recent Interactions */}
        <div className="lg:col-span-1">
          <div className="card h-full">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Interactions</h3>
            {interactions.length === 0 ? (
              <div className="text-center py-8">
                <FileText className="h-12 w-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500">No interactions yet</p>
                <p className="text-sm text-gray-400 mt-1">Log your first interaction above</p>
              </div>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {interactions.slice(0, 5).map((interaction) => (
                  <div
                    key={interaction.id}
                    className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium text-gray-900">{interaction.hcp_name}</p>
                        <p className="text-xs text-gray-500 mt-1">
                          {interaction.interaction_type} • {interaction.specialty || 'Unknown'}
                        </p>
                      </div>
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        interaction.sentiment === 'positive' ? 'bg-green-100 text-green-700' :
                        interaction.sentiment === 'negative' ? 'bg-red-100 text-red-700' :
                        'bg-gray-100 text-gray-700'
                      }`}>
                        {interaction.sentiment || 'neutral'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default LogInteractionScreen
