import { useState, useEffect } from "react"
import { MessageCircle, History, Settings, HelpCircle, Plus, Trash2, ChevronRight, Menu } from "lucide-react"
import { NavLink, useLocation } from "react-router-dom"

import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarHeader,
  SidebarFooter,
  SidebarTrigger,
  useSidebar,
} from "@/components/ui/sidebar"
import { Button } from "@/components/ui/button"
import { useAuth } from "@/contexts/AuthContext"
import { apiService, SessionResponse } from "@/services/api"

const menuItems = [
  { title: "Chat", url: "/", icon: MessageCircle },
  // { title: "Histórico", url: "/history", icon: History }, // Temporariamente oculto
  { title: "Configurações", url: "/settings", icon: Settings },
  // { title: "Ajuda", url: "/help", icon: HelpCircle }, // Temporariamente oculto
]

// Dados estáticos removidos - agora usaremos dados reais da API
// const recentChats = [
//   "Como criar um site?",
//   "Explicar React hooks", 
//   "Tutorial de TypeScript",
//   "Design patterns em JS",
//   "Otimização de performance"
// ]

export function AppSidebar() {
  const { state } = useSidebar()
  const location = useLocation()
  const { user } = useAuth()
  const [recentChats, setRecentChats] = useState<SessionResponse[]>([])
  const [loading, setLoading] = useState(false)

  // Carregar conversas recentes do usuário
  useEffect(() => {
    const loadRecentChats = async () => {
      if (!user) return
      
      try {
        setLoading(true)
        const sessions = await apiService.getSessions()
        // Pegar as 5 conversas mais recentes
        const recent = sessions.slice(0, 5)
        setRecentChats(recent)
      } catch (error) {
        console.error('Erro ao carregar conversas recentes:', error)
      } finally {
        setLoading(false)
      }
    }

    loadRecentChats()
  }, [user])

  const currentPath = location.pathname

  const isActive = (path: string) => currentPath === path
  const getNavCls = ({ isActive }: { isActive: boolean }) =>
    isActive ? "bg-primary/20 text-primary border-r-2 border-primary" : "hover:bg-muted/50 text-muted-foreground hover:text-foreground"

  return (
    <Sidebar className="border-r border-border bg-background">
      <SidebarHeader className="p-4 bg-background">
        {state !== "collapsed" && (
          <Button 
            className="w-full gradient-primary text-white hover:opacity-90 shadow-elegant" 
            size="sm"
          >
            <Plus className="mr-2 h-4 w-4" />
            Nova Conversa
          </Button>
        )}
        {state === "collapsed" && (
          <Button size="sm" className="w-full gradient-primary text-white hover:opacity-90">
            <Plus className="h-4 w-4" />
          </Button>
        )}
      </SidebarHeader>

      <SidebarContent className="bg-background">
        <SidebarGroup>
          {state !== "collapsed" && <SidebarGroupLabel className="text-muted-foreground">Menu Principal</SidebarGroupLabel>}
          <SidebarGroupContent>
            <SidebarMenu>
              {menuItems.map((item) => (
                <SidebarMenuItem key={item.title}>
                  <SidebarMenuButton asChild>
                    <NavLink 
                      to={item.url} 
                      end 
                      className={({ isActive }) => 
                        `flex items-center gap-3 px-3 py-2 rounded-lg transition-all duration-200 ${getNavCls({ isActive })}`
                      }
                    >
                      <item.icon className="h-4 w-4" />
                      {state !== "collapsed" && <span>{item.title}</span>}
                    </NavLink>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>

        {state !== "collapsed" && (
          <SidebarGroup>
            <SidebarGroupLabel className="text-muted-foreground">Conversas Recentes</SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarMenu>
                {loading ? (
                  <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                      <div className="flex items-center gap-3 px-3 py-2 rounded-lg">
                        <MessageCircle className="h-3 w-3 text-muted-foreground animate-pulse" />
                        <span className="text-sm text-muted-foreground">Carregando...</span>
                      </div>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                ) : recentChats.length > 0 ? (
                  recentChats.map((session) => (
                    <SidebarMenuItem key={session.id}>
                      <SidebarMenuButton asChild>
                        <NavLink 
                          to={`/chat/${session.id}`}
                          className="flex items-center justify-between group hover:bg-muted/50 px-3 py-2 rounded-lg cursor-pointer"
                        >
                          <div className="flex items-center gap-3 flex-1 min-w-0">
                            <MessageCircle className="h-3 w-3 text-muted-foreground flex-shrink-0" />
                            <span className="text-sm text-muted-foreground truncate">
                              {session.title || `Conversa ${new Date(session.created_at).toLocaleDateString()}`}
                            </span>
                          </div>
                          <Button
                            size="sm"
                            variant="ghost"
                            className="opacity-0 group-hover:opacity-100 transition-opacity h-6 w-6 p-0 hover:bg-destructive/20 hover:text-destructive"
                            onClick={(e) => {
                              e.preventDefault();
                              e.stopPropagation();
                              // TODO: Implementar função de deletar conversa
                              console.log('Deletar conversa:', session.id);
                            }}
                          >
                            <Trash2 className="h-3 w-3" />
                          </Button>
                        </NavLink>
                      </SidebarMenuButton>
                    </SidebarMenuItem>
                  ))
                ) : (
                  <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                      <div className="flex items-center gap-3 px-3 py-2 rounded-lg">
                        <MessageCircle className="h-3 w-3 text-muted-foreground" />
                        <span className="text-sm text-muted-foreground">Nenhuma conversa ainda</span>
                      </div>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                )}
              </SidebarMenu>
            </SidebarGroupContent>
          </SidebarGroup>
        )}
      </SidebarContent>

      <SidebarFooter className="p-4 bg-background border-t border-border">
        <div className="flex items-center justify-center">
          {state !== "collapsed" && (
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Menu className="h-4 w-4" />
              <span>POWERED BY CREATIVE DATA</span>
            </div>
          )}
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}