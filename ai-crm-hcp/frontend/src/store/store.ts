import { configureStore } from '@reduxjs/toolkit'
import interactionReducer from './features/interactionSlice'

/**
 * Redux store configuration for the AI-First CRM HCP Module.
 * 
 * Uses Redux Toolkit for simplified state management with:
 * - Automatic immutable updates via Immer
 * - Built-in thunk middleware for async operations
 * - DevTools integration for debugging
 */
export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        // Ignore these action types for LangGraph messages
        ignoredActions: ['interaction/setMessages'],
        // Ignore these field paths in state
        ignoredPaths: ['interaction.messages'],
      },
    }),
})

// TypeScript types for the store
export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch
