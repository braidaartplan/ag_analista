import { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, Sparkles, Menu } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { useAuth } from '@/contexts/AuthContext';
import { apiService, MessageResponse } from '@/services/api';
import { useParams } from 'react-router-dom';
import MessageContent from './MessageContent';
import botAvatar from '@/assets/bot-avatar.jpg';
import { useSidebar, SidebarTrigger } from '@/components/ui/sidebar';

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

const ChatBot = () => {
  const { sessionId } = useParams<{ sessionId: string }>();
  const { state, toggleSidebar } = useSidebar();
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'Olá! Eu sou seu assistente virtual. Como posso ajudá-lo hoje?',
      sender: 'bot',
      timestamp: new Date(),
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(sessionId || null);
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { user, logout } = useAuth();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Carregar mensagens da sessão quando sessionId mudar
  useEffect(() => {
    const loadSessionMessages = async () => {
      if (!sessionId || !user) return;

      try {
        setIsLoadingMessages(true);
        const sessionMessages = await apiService.getSessionMessages(sessionId);
        
        // Converter mensagens da API para o formato do componente
        const convertedMessages: Message[] = sessionMessages.map((msg: MessageResponse) => ({
          id: msg.id,
          content: msg.content,
          sender: msg.role === 'user' ? 'user' : 'bot',
          timestamp: new Date(msg.timestamp),
        }));

        // Se há mensagens, substituir as mensagens padrão
        if (convertedMessages.length > 0) {
          setMessages(convertedMessages);
        }
        
        setCurrentSessionId(sessionId);
      } catch (error) {
        console.error('Erro ao carregar mensagens da sessão:', error);
      } finally {
        setIsLoadingMessages(false);
      }
    };

    loadSessionMessages();
  }, [sessionId, user]);

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setIsTyping(true);

    try {
      // Enviar mensagem para a API
      const response = await apiService.sendMessage({
        content: userMessage.content,
        session_id: currentSessionId || undefined,
      });

      // Se não tínhamos uma sessão, usar a nova
      if (!currentSessionId) {
        setCurrentSessionId(response.session.id);
      }

      // Adicionar resposta do bot
      const botMessage: Message = {
        id: response.message.id,
        content: response.message.content,
        sender: 'bot',
        timestamp: new Date(response.message.timestamp),
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error('Erro ao enviar mensagem:', error);
      
      // Fallback para resposta de erro
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: 'Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.',
        sender: 'bot',
        timestamp: new Date(),
      };
      
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const generateBotResponse = (userInput: string): string => {
    const responses = [
      'Entendo sua pergunta. Deixe-me ajudá-lo com isso.',
      'Interessante! Você poderia me dar mais detalhes sobre isso?',
      'Essa é uma excelente pergunta. Vou explicar da melhor forma.',
      'Obrigado por compartilhar isso comigo. Aqui está minha resposta...',
      'Posso ajudá-lo com essa questão. Vamos resolver juntos!',
    ];
    
    if (userInput.toLowerCase().includes('olá') || userInput.toLowerCase().includes('oi')) {
      return 'Olá! É um prazer conversar com você. Em que posso ajudá-lo?';
    }
    
    return responses[Math.floor(Math.random() * responses.length)];
  };

  const handleKeyPress = (e: any) => {
    if (e.key === 'Enter') {
      handleSendMessage();
    }
  };

  return (
    <div className="flex flex-col h-screen bg-chat-background">
      {/* Header */}
      <header className="bg-card border-b border-border px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <SidebarTrigger className="h-8 w-8 text-muted-foreground hover:text-foreground hover:bg-muted/50" />
            <Avatar className="h-10 w-10 shadow-glow">
              <AvatarImage src={botAvatar} alt="Bot Avatar" />
              <AvatarFallback className="gradient-primary">
                <Bot className="h-5 w-5 text-white" />
              </AvatarFallback>
            </Avatar>
            <div>
              <h1 className="text-xl font-semibold text-foreground">🎯 AG Analista</h1>
              <p className="text-sm text-muted-foreground">Assistente de análise de campanhas</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-sm text-muted-foreground">
              Olá, {user?.name || user?.email}
            </span>
            <Button variant="outline" size="sm" onClick={logout}>
              Sair
            </Button>
          </div>
        </div>
      </header>

      {/* Messages Area */}
      <ScrollArea className="flex-1 px-4 py-6">
        <div className="space-y-4 max-w-4xl mx-auto">
          {isLoadingMessages ? (
            <div className="flex items-center justify-center py-8">
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle"></div>
                <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle" style={{ animationDelay: '0.2s' }}></div>
                <span className="text-sm text-muted-foreground ml-2">Carregando conversa...</span>
              </div>
            </div>
          ) : (
            messages.map((message) => (
              <div
                key={message.id}
                className={`flex items-start gap-3 animate-fade-in ${
                  message.sender === 'user' ? 'flex-row-reverse' : ''
                }`}
              >
                <Avatar className="h-8 w-8 flex-shrink-0">
                  {message.sender === 'user' ? (
                    <AvatarFallback className="bg-primary text-primary-foreground">
                      <User className="h-4 w-4" />
                    </AvatarFallback>
                  ) : (
                    <>
                      <AvatarImage src={botAvatar} alt="Bot Avatar" />
                      <AvatarFallback className="gradient-primary">
                        <Bot className="h-4 w-4 text-white" />
                      </AvatarFallback>
                    </>
                  )}
                </Avatar>
                
                <div
                  className={`flex flex-col max-w-[70%] ${
                    message.sender === 'user' ? 'items-end' : 'items-start'
                  }`}
                >
                  <div
                    className={`px-4 py-3 rounded-2xl shadow-message transition-all duration-200 hover:shadow-lg ${
                      message.sender === 'user'
                        ? 'gradient-message text-primary-foreground'
                        : 'gradient-bot text-foreground hover:bg-chat-hover'
                    }`}
                  >
                    <MessageContent content={message.content} sender={message.sender} />
                  </div>
                  <span className="text-xs text-muted-foreground mt-1 px-2">
                    {message.timestamp.toLocaleTimeString([], { 
                      hour: '2-digit', 
                      minute: '2-digit' 
                    })}
                  </span>
                </div>
              </div>
            ))
          )}
          
          {/* Typing Indicator */}
          {isTyping && (
            <div className="flex items-start gap-3 animate-fade-in">
              <Avatar className="h-8 w-8">
                <AvatarImage src={botAvatar} alt="Bot Avatar" />
                <AvatarFallback className="gradient-primary">
                  <Bot className="h-4 w-4 text-white" />
                </AvatarFallback>
              </Avatar>
              <div className="gradient-bot px-4 py-3 rounded-2xl shadow-message">
                <div className="flex gap-1">
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle"></div>
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle" style={{ animationDelay: '0.1s' }}></div>
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce-gentle" style={{ animationDelay: '0.2s' }}></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="bg-card border-t border-border p-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex gap-3 items-end">
            <div className="flex-1 relative">
              <Input
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Digite sua mensagem..."
                className="pr-12 py-3 bg-background border-border rounded-xl shadow-sm focus:shadow-glow transition-all duration-200"
                disabled={isTyping}
              />
              <Sparkles className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground animate-pulse-glow" />
            </div>
            <Button
              onClick={handleSendMessage}
              disabled={!inputValue.trim() || isTyping}
              className="gradient-primary hover:shadow-glow transition-all duration-200 px-4 py-3 rounded-xl"
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatBot;