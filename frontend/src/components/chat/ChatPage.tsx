import React, { useState, useRef, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../../services/api';
import { useAuth } from '../../hooks/useAuth';
import {
  SendIcon,
  UserIcon,
  BotIcon,
  MessageCircleIcon,
  SettingsIcon,
  TrashIcon,
  HeartIcon,
  ThumbsUpIcon,
  ThumbsDownIcon,
  CopyIcon,
  SparklesIcon,
} from 'lucide-react';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  created_at: string;
  conversation_id: string;
}

interface Conversation {
  id: string;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  created_at: string;
  conversation_id: string;
}

// Enhanced Message Bubble with Reactions
const MessageBubble: React.FC<{ 
  message: Message;
  isTyping?: boolean;
  onReact?: (messageId: string, reaction: string) => void;
  onCopy?: (content: string) => void;
}> = ({ message, isTyping = false, onReact, onCopy }) => {
  const [showReactions, setShowReactions] = useState(false);
  const [isHovered, setIsHovered] = useState(false);
  const [copied, setCopied] = useState(false);

  const isUser = message.role === 'user';

  const handleCopy = async () => {
    if (onCopy) {
      onCopy(message.content);
    } else {
      await navigator.clipboard.writeText(message.content);
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleReaction = (reaction: string) => {
    if (onReact) {
      onReact(message.id, reaction);
    }
    setShowReactions(false);
  };

  if (isTyping) {
    return (
      <div className="flex justify-start mb-4">
        <div className="flex max-w-xs lg:max-w-md">
          <div className="flex-shrink-0 mr-3">
            <div className="w-8 h-8 rounded-full flex items-center justify-center bg-gray-500">
              <BotIcon className="h-4 w-4 text-white" />
            </div>
          </div>
          <div className="bg-gray-100 rounded-lg px-4 py-2">
            <div className="flex items-center space-x-1">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
              <span className="text-xs text-gray-500 ml-2">AI is typing...</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <section 
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4 group`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      aria-label={`Message from ${isUser ? 'you' : 'AI assistant'}`}
    >
      <div className={`flex max-w-xs lg:max-w-md ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        <div className={`flex-shrink-0 ${isUser ? 'ml-3' : 'mr-3'}`}>
          <div className={`w-8 h-8 rounded-full flex items-center justify-center transition-transform duration-300 ${
            isUser ? 'bg-blue-500' : 'bg-gray-500'
          } ${isHovered ? 'scale-110' : ''}`}>
            {isUser ? (
              <UserIcon className="h-4 w-4 text-white" />
            ) : (
              <BotIcon className="h-4 w-4 text-white" />
            )}
          </div>
        </div>
        
        <div className="relative">
          <div className={`rounded-lg px-4 py-2 transition-all duration-300 ${
            isUser
              ? 'bg-blue-500 text-white'
              : 'bg-gray-100 text-gray-900'
          } ${isHovered ? 'shadow-lg scale-102' : ''}`}>
            <p className="text-sm whitespace-pre-wrap">{message.content}</p>
            <p className={`text-xs mt-1 ${
              isUser ? 'text-blue-200' : 'text-gray-500'
            }`}>
              {new Date(message.created_at).toLocaleTimeString([], {
                hour: '2-digit',
                minute: '2-digit'
              })}
            </p>
          </div>

          {/* Message Actions */}
          {isHovered && (
            <div className={`absolute ${isUser ? '-left-12' : '-right-12'} top-0 flex flex-col space-y-1 transition-opacity duration-200`}>
              <button
                onClick={() => setShowReactions(!showReactions)}
                className="p-1 bg-white rounded-full shadow-md hover:bg-gray-50 transition-colors duration-200"
                title="Add reaction"
              >
                <HeartIcon className="h-3 w-3 text-gray-600" />
              </button>
              <button
                onClick={handleCopy}
                className="p-1 bg-white rounded-full shadow-md hover:bg-gray-50 transition-colors duration-200"
                title="Copy message"
              >
                {copied ? (
                  <SparklesIcon className="h-3 w-3 text-green-600" />
                ) : (
                  <CopyIcon className="h-3 w-3 text-gray-600" />
                )}
              </button>
            </div>
          )}

          {/* Reactions Popup */}
          {showReactions && (
            <div className={`absolute ${isUser ? '-left-24' : '-right-24'} top-0 bg-white rounded-lg shadow-lg border p-2 flex space-x-1 animate-in slide-in-from-bottom-2 duration-200`}>
              <button
                onClick={() => handleReaction('👍')}
                className="p-1 hover:bg-gray-100 rounded transition-colors duration-200"
                title="Like"
              >
                <ThumbsUpIcon className="h-4 w-4 text-gray-600" />
              </button>
              <button
                onClick={() => handleReaction('👎')}
                className="p-1 hover:bg-gray-100 rounded transition-colors duration-200"
                title="Dislike"
              >
                <ThumbsDownIcon className="h-4 w-4 text-gray-600" />
              </button>
              <button
                onClick={() => handleReaction('❤️')}
                className="p-1 hover:bg-gray-100 rounded transition-colors duration-200"
                title="Love"
              >
                <HeartIcon className="h-4 w-4 text-red-500" />
              </button>
            </div>
          )}
        </div>
      </div>
    </section>
  );
};

const ConversationItem: React.FC<{
  conversation: Conversation;
  isActive: boolean;
  onClick: () => void;
  onDelete: () => void;
}> = ({ conversation, isActive, onClick, onDelete }) => {
  return (
    <button
      className={`w-full text-left flex items-center justify-between p-3 rounded-lg transition-colors ${
        isActive
          ? 'bg-blue-50 border border-blue-200'
          : 'hover:bg-gray-50'
      }`}
      onClick={onClick}
      aria-label={`Select conversation: ${conversation.title || 'New Conversation'}`}
    >
      <div className="flex-1 min-w-0">
        <h4 className="text-sm font-medium text-gray-900 truncate">
          {conversation.title || 'New Conversation'}
        </h4>
        <p className="text-xs text-gray-500">
          {conversation.message_count} messages • {new Date(conversation.updated_at).toLocaleDateString()}
        </p>
      </div>
      <button
        onClick={(e) => {
          e.stopPropagation();
          onDelete();
        }}
        className="p-1 text-gray-400 hover:text-red-500 transition-colors"
        title="Delete conversation"
        aria-label="Delete conversation"
      >
        <TrashIcon className="h-4 w-4" />
      </button>
    </button>
  );
};

const ChatPage: React.FC = () => {
  const [message, setMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();

  // Fetch chat history
  const { data: chatHistory, isLoading: chatHistoryLoading } = useQuery({
    queryKey: ['chat-history'],
    queryFn: () => apiService.getChatHistory({ limit: 50 }),
  });

  // Send message mutation
  const sendMessageMutation = useMutation({
    mutationFn: (message: string) => apiService.sendChatMessage({ message }),
    onMutate: () => {
      setIsTyping(true);
    },
    onSuccess: () => {
      setMessage('');
      setIsTyping(false);
      queryClient.invalidateQueries({ queryKey: ['chat-history'] });
    },
    onError: (error: any) => {
      console.error('Failed to send message:', error);
      setIsTyping(false);
    },
  });

  // Get user from auth
  const { user } = useAuth();

  // Get messages from chat history
  const messages = chatHistory?.data || [];

  // Get conversations list
  const { data: conversations, isLoading: conversationsLoading } = useQuery({
    queryKey: ['conversations'],
    queryFn: () => apiService.getConversations(),
    enabled: !!user,
  });

  // Sidebar state
  const [showSidebar, setShowSidebar] = useState(false);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);

  // Get active conversation
  const activeConversation = conversations?.data?.find(
    (conv: Conversation) => conv.id === activeConversationId
  );

  // Handlers
  const handleNewConversation = () => {
    setActiveConversationId(null);
    // Optionally clear chat history or reset state
  };

  const handleDeleteConversation = (conversationId: string) => {
    // For now, just log the action. In a real implementation, this would call an API
    console.log('Delete conversation:', conversationId);
  };

  const handleCopyMessage = async (content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy message:', error);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;

    sendMessageMutation.mutate(message);
  };

  return (
    <div className="flex h-full">
      {/* Sidebar */}
      {showSidebar && (
        <div className="w-80 bg-white border-r border-gray-200 flex flex-col">
          <div className="p-4 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">Conversations</h2>
              <button
                onClick={() => setShowSidebar(false)}
                className="p-1 text-gray-400 hover:text-gray-600"
              >
                ✕
              </button>
            </div>
            <button
              onClick={handleNewConversation}
              className="w-full mt-3 btn btn-primary flex items-center justify-center"
            >
              <MessageCircleIcon className="h-4 w-4 mr-2" />
              New Conversation
            </button>
          </div>

          <div className="flex-1 overflow-y-auto p-4">
            {conversationsLoading ? (
              <div className="space-y-3">
                {['conv-1', 'conv-2', 'conv-3'].map((key) => (
                  <div key={key} className="animate-pulse">
                    <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                    <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                  </div>
                ))}
              </div>
            ) : (
              <>
                {conversations?.data && conversations.data.length > 0 ? (
                  <div className="space-y-2">
                    {conversations.data.map((conversation: Conversation) => (
                      <ConversationItem
                        key={conversation.id}
                        conversation={conversation}
                        isActive={conversation.id === activeConversationId}
                        onClick={() => setActiveConversationId(conversation.id)}
                        onDelete={() => handleDeleteConversation(conversation.id)}
                      />
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <MessageCircleIcon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                    <h4 className="text-lg font-medium text-gray-900 mb-2">No conversations yet</h4>
                    <p className="text-gray-500 text-sm">
                      Start a new conversation to begin chatting with your AI coach!
                    </p>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Chat Header */}
        <div className="bg-white border-b border-gray-200 p-4 flex items-center justify-between">
          <div className="flex items-center">
            {!showSidebar && (
              <button
                onClick={() => setShowSidebar(true)}
                className="p-2 mr-3 text-gray-400 hover:text-gray-600"
              >
                ☰
              </button>
            )}
            <div>
              <h1 className="text-xl font-semibold text-gray-900">
                {activeConversation?.title || 'AI Life Coach Chat'}
              </h1>
              <p className="text-sm text-gray-500">
                {activeConversation
                  ? `${activeConversation.message_count} messages`
                  : 'Start a conversation with your AI coach'
                }
              </p>
            </div>
          </div>
          <button className="p-2 text-gray-400 hover:text-gray-600">
            <SettingsIcon className="h-5 w-5" />
          </button>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4">
          {chatHistoryLoading ? (
            <div className="space-y-4">
              {['msg-1', 'msg-2', 'msg-3'].map((key) => (
                <div key={key} className="animate-pulse flex justify-start">
                  <div className="flex max-w-xs lg:max-w-md">
                    <div className="w-8 h-8 bg-gray-200 rounded-full mr-3"></div>
                    <div className="bg-gray-200 rounded-lg px-4 py-2 w-64">
                      <div className="h-4 bg-gray-300 rounded mb-2"></div>
                      <div className="h-3 bg-gray-300 rounded w-3/4"></div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <>
              {messages && messages.length > 0 ? (
                <div className="space-y-4">
                  {messages.map((msg: any) => (
                    <MessageBubble 
                      key={msg.id} 
                      message={{
                        id: msg.id,
                        content: msg.message,
                        role: msg.sender === 'user' ? 'user' : 'assistant',
                        created_at: msg.created_at,
                        conversation_id: 'current'
                      }}
                      onCopy={handleCopyMessage}
                    />
                  ))}
                  
                  {/* Typing indicator */}
                  {isTyping && (
                    <MessageBubble 
                      message={{
                        id: 'typing',
                        content: '',
                        role: 'assistant',
                        created_at: new Date().toISOString(),
                        conversation_id: 'current'
                      }}
                      isTyping={true}
                    />
                  )}
                  
                  <div ref={messagesEndRef} />
                </div>
              ) : (
                <div className="flex items-center justify-center h-full">
                  <div className="text-center">
                    <BotIcon className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-xl font-medium text-gray-900 mb-2">
                      Welcome to your AI Life Coach! 🤖
                    </h3>
                    <p className="text-gray-500 mb-6 max-w-md">
                      I'm here to help you achieve your goals, manage your time, and live a more fulfilling life.
                      Ask me anything about productivity, motivation, goal setting, or personal development!
                    </p>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-lg mx-auto">
                      <div className="p-3 bg-gray-50 rounded-lg text-left">
                        <p className="text-sm text-gray-700">
                          💡 "Help me create a study schedule for my exams"
                        </p>
                      </div>
                      <div className="p-3 bg-gray-50 rounded-lg text-left">
                        <p className="text-sm text-gray-700">
                          🎯 "How can I stay motivated to exercise daily?"
                        </p>
                      </div>
                      <div className="p-3 bg-gray-50 rounded-lg text-left">
                        <p className="text-sm text-gray-700">
                          ⏰ "Tips for better time management"
                        </p>
                      </div>
                      <div className="p-3 bg-gray-50 rounded-lg text-left">
                        <p className="text-sm text-gray-700">
                          📈 "How to track and measure my progress"
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </div>

        {/* Message Input */}
        <div className="bg-white border-t border-gray-200 p-4">
          {/* Quick Action Suggestions */}
          <div className="mb-3 flex flex-wrap gap-2">
            {[
              "Help me create a study schedule",
              "How to stay motivated?",
              "Tips for better time management",
              "Track my progress"
            ].map((suggestion) => (
              <button
                key={`suggestion-${suggestion.replace(/\s+/g, '-').toLowerCase()}`}
                onClick={() => setMessage(suggestion)}
                className="px-3 py-1 text-xs bg-blue-50 text-blue-700 rounded-full hover:bg-blue-100 transition-colors duration-200 animate-in slide-in-from-left"
                style={{ animationDelay: `${[
                  "Help me create a study schedule",
                  "How to stay motivated?",
                  "Tips for better time management",
                  "Track my progress"
                ].indexOf(suggestion) * 100}ms` }}
              >
                {suggestion}
              </button>
            ))}
          </div>

          <form onSubmit={handleSendMessage} className="flex space-x-3">
            <div className="flex-1 relative">
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Type your message here... (Shift+Enter for new line)"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none transition-all duration-200"
                rows={1}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage(e);
                  }
                }}
                style={{
                  minHeight: '48px',
                  maxHeight: '120px',
                  height: 'auto'
                }}
                onInput={(e) => {
                  const target = e.target as HTMLTextAreaElement;
                  target.style.height = 'auto';
                  target.style.height = Math.min(target.scrollHeight, 120) + 'px';
                }}
              />
              
              {/* Character count */}
              <div className="absolute bottom-2 right-3 text-xs text-gray-400">
                {message.length}/1000
              </div>
            </div>
            
            <button
              type="submit"
              disabled={!message.trim() || sendMessageMutation.isPending}
              className="btn btn-primary flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 transform hover:scale-105 active:scale-95"
            >
              {sendMessageMutation.isPending ? (
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              ) : (
                <SendIcon className="h-4 w-4" />
              )}
            </button>
          </form>
          
          {/* Typing indicator for user */}
          {message.trim() && (
            <div className="mt-2 text-xs text-gray-500 flex items-center">
              <SparklesIcon className="h-3 w-3 mr-1 animate-pulse" />
              Press Enter to send, Shift+Enter for new line
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChatPage;