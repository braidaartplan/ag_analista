// Configuração base da API
const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

// Tipos para as requisições e respostas da API
export interface LoginRequest {
  email: string;
  password?: string;
}

export interface RegisterRequest {
  email: string;
  name: string;
  password?: string;
}

export interface MessageRequest {
  content: string;
  session_id?: string;
  model_name?: string;
}

export interface MessageResponse {
  id: string;
  session_id: string;
  content: string;
  role: string;
  timestamp: string;
}

export interface SessionResponse {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ChatResponse {
  message: MessageResponse;
  session: SessionResponse;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    name: string;
  };
}

export interface UserResponse {
  id: string;
  email: string;
  name: string;
}

// Classe para gerenciar as chamadas da API
class ApiService {
  private baseURL: string;
  private token: string | null = null;

  constructor() {
    this.baseURL = API_BASE_URL;
    this.token = localStorage.getItem('access_token');
  }

  private getHeaders(): HeadersInit {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    return headers;
  }

  private async handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Erro desconhecido' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }
    return response.json();
  }

  // Métodos de autenticação
  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await fetch(`${this.baseURL}/auth/login`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });

    const result = await this.handleResponse<TokenResponse>(response);
    this.token = result.access_token;
    localStorage.setItem('access_token', this.token);
    return result;
  }

  async register(data: RegisterRequest): Promise<TokenResponse> {
    const response = await fetch(`${this.baseURL}/auth/register`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });

    const result = await this.handleResponse<TokenResponse>(response);
    this.token = result.access_token;
    localStorage.setItem('access_token', this.token);
    return result;
  }

  async getCurrentUser(): Promise<UserResponse> {
    const response = await fetch(`${this.baseURL}/auth/me`, {
      headers: this.getHeaders(),
    });

    return this.handleResponse<UserResponse>(response);
  }

  // Métodos de chat
  async sendMessage(data: MessageRequest): Promise<ChatResponse> {
    const response = await fetch(`${this.baseURL}/chat/message`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify(data),
    });

    return this.handleResponse<ChatResponse>(response);
  }

  async getSessions(): Promise<SessionResponse[]> {
    const response = await fetch(`${this.baseURL}/chat/sessions`, {
      headers: this.getHeaders(),
    });

    return this.handleResponse<SessionResponse[]>(response);
  }

  async getSessionMessages(sessionId: string): Promise<MessageResponse[]> {
    const response = await fetch(`${this.baseURL}/chat/sessions/${sessionId}/messages`, {
      headers: this.getHeaders(),
    });

    return this.handleResponse<MessageResponse[]>(response);
  }

  async createSession(): Promise<SessionResponse> {
    const response = await fetch(`${this.baseURL}/chat/sessions`, {
      method: 'POST',
      headers: this.getHeaders(),
    });

    return this.handleResponse<SessionResponse>(response);
  }

  async updateSessionTitle(sessionId: string, title: string): Promise<void> {
    const response = await fetch(`${this.baseURL}/chat/sessions/${sessionId}/title`, {
      method: 'PUT',
      headers: this.getHeaders(),
      body: JSON.stringify({ title }),
    });

    await this.handleResponse<void>(response);
  }

  async deleteSession(sessionId: string): Promise<void> {
    const response = await fetch(`${this.baseURL}/chat/sessions/${sessionId}`, {
      method: 'DELETE',
      headers: this.getHeaders(),
    });

    await this.handleResponse<void>(response);
  }

  // Método para logout
  logout(): void {
    this.token = null;
    localStorage.removeItem('access_token');
  }

  // Verificar se está autenticado
  isAuthenticated(): boolean {
    return !!this.token;
  }
}

export const apiService = new ApiService();