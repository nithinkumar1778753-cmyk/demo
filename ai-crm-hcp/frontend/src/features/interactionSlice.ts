import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit'
import api from '../services/api'

/**
 * Interaction Slice - Manages state for the Log Interaction Screen
 * 
 * Handles both structured form and conversational chat modes,
 * including AI agent communication and interaction data.
 */

// Types
export type Mode = 'form' | 'chat'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  toolCalls?: any[]
}

export interface Interaction {
  id?: number
  hcp_name: string
  specialty?: string
  date?: string
  interaction_type: string
  notes?: string
  summary?: string
  sentiment?: string
  next_best_action?: string
  created_at?: string
  updated_at?: string
}

interface InteractionState {
  mode: Mode
  messages: Message[]
  currentInteraction: Interaction | null
  loading: boolean
  error: string | null
  interactions: Interaction[]
}

const initialState: InteractionState = {
  mode: 'form',
  messages: [],
  currentInteraction: null,
  loading: false,
  error: null,
  interactions: [],
}

/**
 * Async thunk to send message to AI agent
 */
export const sendMessageToAgent = createAsyncThunk(
  'interaction/sendMessageToAgent',
  async (message: string, { dispatch }) => {
    // Add user message to state immediately
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: new Date(),
    }
    dispatch(addMessage(userMessage))

    try {
      const response = await api.post('/api/interactions/chat', {
        message,
        thread_id: 'default-thread',
      })

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date(),
        toolCalls: response.data.tool_calls,
      }

      return assistantMessage
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to send message to agent')
    }
  }
)

/**
 * Async thunk to submit structured form
 */
export const submitStructuredForm = createAsyncThunk(
  'interaction/submitStructuredForm',
  async (interactionData: Partial<Interaction>, { rejectWithValue }) => {
    try {
      const response = await api.post('/api/interactions', interactionData)
      return response.data
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to create interaction')
    }
  }
)

/**
 * Async thunk to fetch all interactions
 */
export const fetchInteractions = createAsyncThunk(
  'interaction/fetchInteractions',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.get('/api/interactions')
      return response.data
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch interactions')
    }
  }
)

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setMode: (state, action: PayloadAction<Mode>) => {
      state.mode = action.payload
    },
    addMessage: (state, action: PayloadAction<Message>) => {
      state.messages.push(action.payload)
    },
    setMessages: (state, action: PayloadAction<Message[]>) => {
      state.messages = action.payload
    },
    setCurrentInteraction: (state, action: PayloadAction<Interaction | null>) => {
      state.currentInteraction = action.payload
    },
    clearError: (state) => {
      state.error = null
    },
  },
  extraReducers: (builder) => {
    builder
      // Send message to agent
      .addCase(sendMessageToAgent.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(sendMessageToAgent.fulfilled, (state, action) => {
        state.loading = false
        state.messages.push(action.payload)
      })
      .addCase(sendMessageToAgent.rejected, (state, action) => {
        state.loading = false
        state.error = action.error.message || 'Failed to send message'
      })
      // Submit structured form
      .addCase(submitStructuredForm.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(submitStructuredForm.fulfilled, (state, action) => {
        state.loading = false
        state.currentInteraction = action.payload
        state.interactions.unshift(action.payload)
      })
      .addCase(submitStructuredForm.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      // Fetch interactions
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false
        state.interactions = action.payload
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
  },
})

export const {
  setMode,
  addMessage,
  setMessages,
  setCurrentInteraction,
  clearError,
} = interactionSlice.actions

export default interactionSlice.reducer
