import React, { createContext, useReducer, type ReactNode } from 'react';
import type { ChatMessage, Quote } from '../types';

interface ChatState {
  sessionId: string | null;
  messages: ChatMessage[];
  isLoading: boolean;
  currentQuote: Quote | null;
  error: string | null;
}

type ChatAction = 
  | { type: 'SET_SESSION'; payload: string }
  | { type: 'ADD_MESSAGE'; payload: ChatMessage }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_QUOTE'; payload: Quote }
  | { type: 'SET_ERROR'; payload: string }
  | { type: 'CLEAR_CHAT' };

const initialState: ChatState = {
  sessionId: null,
  messages: [],
  isLoading: false,
  currentQuote: null,
  error: null,
};

const chatReducer = (state: ChatState, action: ChatAction): ChatState => {
  switch (action.type) {
    case 'SET_SESSION':
      return { ...state, sessionId: action.payload };
    case 'ADD_MESSAGE':
      return { ...state, messages: [...state.messages, action.payload] };
    case 'SET_LOADING':
      return { ...state, isLoading: action.payload };
    case 'SET_QUOTE':
      return { ...state, currentQuote: action.payload };
    case 'SET_ERROR':
      return { ...state, error: action.payload, isLoading: false };
    case 'CLEAR_CHAT':
      return initialState;
    default:
      return state;
  }
};

interface ChatContextProps extends ChatState {
  dispatch: React.Dispatch<ChatAction>;
}

export const ChatContext = createContext<ChatContextProps>({
  ...initialState,
  dispatch: () => null,
});

export const ChatProvider = ({ children }: { children: ReactNode }) => {
  const [state, dispatch] = useReducer(chatReducer, initialState);

  return (
    <ChatContext.Provider value={{ ...state, dispatch }}>
      {children}
    </ChatContext.Provider>
  );
};
