import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, useNavigate, useLocation } from "react-router-dom";
import { ThemeProvider } from "next-themes";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import { LoginForm } from "./components/LoginForm";
import { Layout } from "./components/Layout";
import Index from "./pages/Index";
import NotFound from "./pages/NotFound";
import { Settings } from "./components/Settings";
import { useEffect, useState } from "react";

const queryClient = new QueryClient();

const AppContent = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [settingsOpen, setSettingsOpen] = useState(false);

  // Detectar quando a rota é /settings e abrir o dialog
  useEffect(() => {
    if (location.pathname === '/settings') {
      setSettingsOpen(true);
    }
  }, [location.pathname]);

  // Quando o dialog fechar, navegar de volta para a página anterior ou home
  const handleSettingsClose = () => {
    setSettingsOpen(false);
    navigate(-1); // Volta para a página anterior
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto mb-4"></div>
          <p>Carregando...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginForm />;
  }

  return (
    <Layout>
      <Routes>
              <Route path="/" element={<Index />} />
              <Route path="/chat/:sessionId" element={<Index />} />
              <Route path="/history" element={<div className="p-8 text-center text-muted-foreground">Histórico em breve...</div>} />
              <Route path="/settings" element={<Index />} />
              <Route path="/help" element={<div className="p-8 text-center text-muted-foreground">Ajuda em breve...</div>} />
              <Route path="*" element={<NotFound />} />
            </Routes>
      
      {/* Dialog de configurações controlado por estado */}
      <Settings 
        open={settingsOpen}
        onOpenChange={handleSettingsClose}
      />
    </Layout>
  );
};

const App = () => (
  <QueryClientProvider client={queryClient}>
    <ThemeProvider attribute="class" defaultTheme="light" enableSystem>
      <TooltipProvider>
        <Toaster />
        <Sonner />
        <AuthProvider>
          <BrowserRouter>
            <AppContent />
          </BrowserRouter>
        </AuthProvider>
      </TooltipProvider>
    </ThemeProvider>
  </QueryClientProvider>
);

export default App;
