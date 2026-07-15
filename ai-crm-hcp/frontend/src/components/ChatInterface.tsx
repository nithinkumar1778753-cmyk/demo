import React, { useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Send, Bot, User, Loader2, Sparkles, Tool } from 'lucide-react'
import { RootState, AppDispatch } from '../store/store'
import { sendMessageToAgent } from '../features/interactionSlice'

/**
 * Chat interface component for conversational interaction logging.
 * Provides a Messenger-style UI for chatting with the AI agent.
 */
const ChatInterface: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>()
  const { messages, loading } = useSelector((state: RootState) => state.interaction)
  const [inputValue, setInputValue] = React.useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputValue.trim() || loading) return

    const message = inputValue.trim()
    setInputValue('')
    
    try {
      await dispatch(sendMessageToAgent(message)).unwrap()
    } catch (error) {
      console.error('Failed to send message:', error)
    }
  }

  const formatTime = (date: Date) => {
    return new Date(date).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  return (
    <div className="card flex flex-col h-[600px]">
      {/* Chat Header */}
      <div className="border-b border-gray-200 pb-4 mb-4">
        <div className="flex items-center space-x-3">
          <div className="bg-gradient-to-br from-blue-500 to-indigo-600 p-2 rounded-lg">
            <Bot className="h-6 w-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">AI CRM Assistant</h3>
            <p className="text-sm text-gray-500 flex items-center">
              <Sparkles className="h-3 w-3 mr-1 text-yellow-500" />
              Powered by Groq AI
            </p>
          </div>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center text-gray-500">
            <Bot className="h-16 w-16 text-gray-300 mb-4" />
            <h4 className="text-lg font-medium text-gray-700 mb-2">Start a Conversation</h4>
            <p className="text-sm max-w-md">
              Tell me about your interaction with an HCP. For example:
            </p>
            <div className="mt-4 space-y-2">
              <button
                onClick={() => setInputValue("Log a meeting with Dr. Smith about our new diabetes medication")}
                className="text-xs bg-blue-50 hover:bg-blue-100 text-blue-700 px-3 py-2 rounded-lg transition-colors"
              >
                "Log a meeting with Dr. Smith about our new diabetes medication"
              </button>
              <button
                onClick={() => setInputValue("What's the profile for Dr. Johnson?")}
                className="text-xs bg-blue-50 hover:bg-blue-100 text-blue-700 px-3 py-2 rounded-lg transition-colors block w-full"
              >
                "What's the profile for Dr. Johnson?"
              </button>
              <button
                onClick={() => setInputValue("Suggest next best action for my last interaction")}
                className="text-xs bg-blue-50 hover:bg-blue-100 text-blue-700 px-3 py-2 rounded-lg transition-colors block w-full"
              >
                "Suggest next best action for my last interaction"
              </button>
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <div className="flex items-start space-x-2">
                  {message.role === 'assistant' && (
                    <Bot className="h-5 w-5 text-blue-600 flex-shrink-0 mt-0.5" />
                  )}
                  <div className="flex-1">
                    <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                    
                    {/* Show tool call indicators */}
                    {message.toolCalls && message.toolCalls.length > 0 && (
                      <div className="mt-2 space-y-1">
                        {message.toolCalls.map((toolCall, index) => (
                          <div
                            key={index}
                            className="flex items-center space-x-2 text-xs bg-white/50 px-2 py-1 rounded"
                          >
                            <Tool className="h-3 w-3" />
                            <span className="font-medium">
                              Using: {toolCall.name || 'tool'}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                    
                    <p
                      className={`text-xs mt-1 ${
                        message.role === 'user' ? 'text-blue-200' : 'text-gray-500'
                      }`}
                    >
                      {formatTime(message.timestamp)}
                    </p>
                  </div>
                  {message.role === 'user' && (
                    <User className="h-5 w-5 flex-shrink-0 mt-0.5" />
                  )}
                </div>
              </div>
            </div>
          ))
        )}

        {/* Loading indicator */}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-2xl px-4 py-3 flex items-center space-x-2">
              <Bot className="h-5 w-5 text-blue-600" />
              <Loader2 className="h-4 w-4 text-blue-600 animate-spin" />
              <span className="text-sm text-gray-600">AI is thinking...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <form onSubmit={handleSubmit} className="border-t border-gray-200 pt-4">
        <div className="flex space-x-3">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Type your message... (e.g., 'Log a meeting with Dr. Smith')"
            disabled={loading}
            className="input-field flex-1"
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                handleSubmit(e)
              }
            }}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || loading}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
          >
            <Send className="h-4 w-4" />
            <span>Send</span>
          </button>
        </div>
        <p className="text-xs text-gray-500 mt-2 text-center">
          Press Enter to send • The AI will automatically log interactions and suggest actions
        </p>
      </form>
    </div>
  )
}

export default ChatInterface
