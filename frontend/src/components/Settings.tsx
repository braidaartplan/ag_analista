import { useState, useEffect } from "react"
import { Settings as SettingsIcon, User, MessageSquare, Monitor, Database, Eye, EyeOff } from "lucide-react"
import { useTheme } from "@/hooks/useTheme"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@/components/ui/tabs"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Switch } from "@/components/ui/switch"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Separator } from "@/components/ui/separator"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface SettingsProps {
  trigger?: React.ReactNode
  open?: boolean
  onOpenChange?: (open: boolean) => void
}

export function Settings({ trigger, open: externalOpen, onOpenChange }: SettingsProps) {
  const [internalOpen, setInternalOpen] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [changePasswordOpen, setChangePasswordOpen] = useState(false)
  
  // Hook para gerenciar tema
  const { theme, setTheme } = useTheme()
  
  // Estado para tamanho da fonte
  const [fontSize, setFontSize] = useState(() => {
    return localStorage.getItem('fontSize') || 'medium'
  })
  
  // Usar o estado externo se fornecido, caso contrário usar o interno
  const open = externalOpen !== undefined ? externalOpen : internalOpen
  const setOpen = onOpenChange || setInternalOpen
  
  // Estados para os campos de configuração
  const [aiModel, setAiModel] = useState("gpt-4")
  const [systemPrompt, setSystemPrompt] = useState("Você é um assistente útil e prestativo.")
  const [showTimestamps, setShowTimestamps] = useState(true)
  const [soundNotifications, setSoundNotifications] = useState(false)
  const [autoSave, setAutoSave] = useState(true)
  const [username, setUsername] = useState("Usuário")
  const [email, setEmail] = useState("usuario@exemplo.com")

  // Aplicar tamanho da fonte ao body quando mudar
  useEffect(() => {
    const root = document.documentElement
    root.classList.remove('text-sm', 'text-base', 'text-lg')
    
    switch (fontSize) {
      case 'small':
        root.classList.add('text-sm')
        break
      case 'large':
        root.classList.add('text-lg')
        break
      default:
        root.classList.add('text-base')
    }
    
    localStorage.setItem('fontSize', fontSize)
  }, [fontSize])

  const handleSave = () => {
    // TODO: Implementar lógica de salvamento
    console.log("Salvando configurações...")
    setOpen(false)
  }

  const handleExportData = () => {
    // TODO: Implementar exportação de dados
    console.log("Exportando dados...")
  }

  const handleChangePassword = () => {
    setChangePasswordOpen(true)
  }

  const handleLogout = () => {
    // TODO: Implementar logout
    console.log("Fazendo logout...")
  }

  return (
    <>
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogTrigger asChild>
          {trigger || (
            <Button variant="outline" size="sm">
              <SettingsIcon className="h-4 w-4 mr-2" />
              Configurações
            </Button>
          )}
        </DialogTrigger>
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <SettingsIcon className="h-5 w-5" />
              Configurações
            </DialogTitle>
            <DialogDescription>
              Personalize sua experiência com o ChatBot AI
            </DialogDescription>
          </DialogHeader>

          <Tabs defaultValue="chat" className="w-full">
            <TabsList className="grid w-full grid-cols-4">
              <TabsTrigger value="chat" className="flex items-center gap-2">
                <MessageSquare className="h-4 w-4" />
                Chat
              </TabsTrigger>
              <TabsTrigger value="interface" className="flex items-center gap-2">
                <Monitor className="h-4 w-4" />
                Interface
              </TabsTrigger>
              <TabsTrigger value="data" className="flex items-center gap-2">
                <Database className="h-4 w-4" />
                Dados
              </TabsTrigger>
              <TabsTrigger value="account" className="flex items-center gap-2">
                <User className="h-4 w-4" />
                Conta
              </TabsTrigger>
            </TabsList>

            {/* Aba Chat */}
            <TabsContent value="chat" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Configurações do Chat</CardTitle>
                  <CardDescription>
                    Configure o comportamento do assistente de IA
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="ai-model">Modelo de IA</Label>
                    <Select value={aiModel} onValueChange={setAiModel}>
                      <SelectTrigger>
                        <SelectValue placeholder="Selecione o modelo" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="gpt-5">GPT-5</SelectItem>
                        <SelectItem value="gpt-5-2025-08-07">GPT-5 2025-08-07</SelectItem>
                        <SelectItem value="gpt-5-mini">GPT-5 Mini</SelectItem>
                        <SelectItem value="gpt-5-nano">GPT-5 Nano</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="system-prompt">Prompt do Sistema</Label>
                    <Textarea
                      id="system-prompt"
                      placeholder="Digite o prompt do sistema..."
                      value={systemPrompt}
                      onChange={(e) => setSystemPrompt(e.target.value)}
                      rows={4}
                    />
                    <p className="text-sm text-muted-foreground">
                      Define como o assistente deve se comportar e responder
                    </p>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* Aba Interface */}
            <TabsContent value="interface" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Configurações da Interface</CardTitle>
                  <CardDescription>
                    Personalize a aparência e comportamento da interface
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="space-y-2">
                    <Label htmlFor="theme">Tema</Label>
                    <Select value={theme} onValueChange={(value: 'light' | 'dark' | 'system') => setTheme(value)}>
                      <SelectTrigger>
                        <SelectValue placeholder="Selecione o tema" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="light">Claro</SelectItem>
                        <SelectItem value="dark">Escuro</SelectItem>
                        <SelectItem value="system">Sistema</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="font-size">Tamanho da Fonte</Label>
                    <Select value={fontSize} onValueChange={setFontSize}>
                      <SelectTrigger>
                        <SelectValue placeholder="Selecione o tamanho" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="small">Pequeno</SelectItem>
                        <SelectItem value="medium">Médio</SelectItem>
                        <SelectItem value="large">Grande</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <Separator />

                  <div className="flex items-center justify-between">
                    <div className="space-y-0.5">
                      <Label htmlFor="show-timestamps">Mostrar Timestamps</Label>
                      <p className="text-sm text-muted-foreground">
                        Exibe horário das mensagens no chat
                      </p>
                    </div>
                    <Switch
                      id="show-timestamps"
                      checked={showTimestamps}
                      onCheckedChange={setShowTimestamps}
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <div className="space-y-0.5">
                      <Label htmlFor="sound-notifications">Som de Notificação</Label>
                      <p className="text-sm text-muted-foreground">
                        Reproduz som quando receber novas mensagens
                      </p>
                    </div>
                    <Switch
                      id="sound-notifications"
                      checked={soundNotifications}
                      onCheckedChange={setSoundNotifications}
                    />
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* Aba Dados */}
            <TabsContent value="data" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Gerenciamento de Dados</CardTitle>
                  <CardDescription>
                    Configure como seus dados são armazenados e gerenciados
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="flex items-center justify-between">
                    <div className="space-y-0.5">
                      <Label htmlFor="auto-save">Auto-salvar Conversas</Label>
                      <p className="text-sm text-muted-foreground">
                        Salva automaticamente suas conversas
                      </p>
                    </div>
                    <Switch
                      id="auto-save"
                      checked={autoSave}
                      onCheckedChange={setAutoSave}
                    />
                  </div>

                  <Separator />

                  <div className="space-y-4">
                    <div>
                      <Label>Exportar Dados</Label>
                      <p className="text-sm text-muted-foreground mb-3">
                        Baixe uma cópia de todas as suas conversas e configurações
                      </p>
                      <Button onClick={handleExportData} variant="outline">
                        Exportar Dados
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            {/* Aba Conta */}
            <TabsContent value="account" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Informações da Conta</CardTitle>
                  <CardDescription>
                    Gerencie suas informações pessoais e configurações de segurança
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="username">Nome de Usuário</Label>
                      <Input
                        id="username"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        placeholder="Digite seu nome"
                      />
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="email">Email</Label>
                      <Input
                        id="email"
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="Digite seu email"
                      />
                    </div>
                  </div>

                  <Separator />

                  <div className="space-y-4">
                    <div>
                      <Label>Segurança</Label>
                      <p className="text-sm text-muted-foreground mb-3">
                        Gerencie sua senha e configurações de segurança
                      </p>
                      <Button onClick={handleChangePassword} variant="outline">
                        Alterar Senha
                      </Button>
                    </div>

                    <Separator />

                    <div>
                      <Label>Sessão</Label>
                      <p className="text-sm text-muted-foreground mb-3">
                        Sair da sua conta atual
                      </p>
                      <Button onClick={handleLogout} variant="destructive">
                        Logout
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>

          <div className="flex justify-end gap-3 pt-4 border-t">
            <Button variant="outline" onClick={() => setOpen(false)}>
              Cancelar
            </Button>
            <Button onClick={handleSave}>
              Salvar Configurações
            </Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Dialog para alterar senha */}
      <Dialog open={changePasswordOpen} onOpenChange={setChangePasswordOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Alterar Senha</DialogTitle>
            <DialogDescription>
              Digite sua senha atual e a nova senha
            </DialogDescription>
          </DialogHeader>
          
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="current-password">Senha Atual</Label>
              <div className="relative">
                <Input
                  id="current-password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Digite sua senha atual"
                />
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="absolute right-0 top-0 h-full px-3 py-2 hover:bg-transparent"
                  onClick={() => setShowPassword(!showPassword)}
                >
                  {showPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </Button>
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="new-password">Nova Senha</Label>
              <Input
                id="new-password"
                type="password"
                placeholder="Digite sua nova senha"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="confirm-password">Confirmar Nova Senha</Label>
              <Input
                id="confirm-password"
                type="password"
                placeholder="Confirme sua nova senha"
              />
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-4">
            <Button variant="outline" onClick={() => setChangePasswordOpen(false)}>
              Cancelar
            </Button>
            <Button onClick={() => setChangePasswordOpen(false)}>
              Alterar Senha
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </>
  )
}