import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from 'recharts';

interface MessageContentProps {
  content: string;
  sender: 'user' | 'bot';
}

const MessageContent: React.FC<MessageContentProps> = ({ content, sender }) => {
  // Se for mensagem do usuário, renderizar como texto simples
  if (sender === 'user') {
    return <p className="text-sm leading-relaxed">{content}</p>;
  }

  // Detectar se há dados de gráfico no conteúdo
  const chartRegex = /<chart type="(bar|line|pie)" data=\{([^}]+)\}[^>]*>/g;
  const parts = content.split(chartRegex);
  
  const renderChart = (type: string, dataStr: string) => {
    try {
      const data = JSON.parse(dataStr);
      const colors = ['#3b82f6', '#ef4444', '#22c55e', '#f59e0b', '#8b5cf6', '#ec4899'];
      
      switch (type) {
        case 'bar':
          return (
            <div className="my-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis 
                    dataKey="name" 
                    className="text-xs fill-muted-foreground"
                  />
                  <YAxis className="text-xs fill-muted-foreground" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'hsl(var(--card))',
                      border: '1px solid hsl(var(--border))',
                      borderRadius: '8px'
                    }}
                  />
                  <Bar dataKey="value" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          );
        
        case 'line':
          return (
            <div className="my-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis 
                    dataKey="name" 
                    className="text-xs fill-muted-foreground"
                  />
                  <YAxis className="text-xs fill-muted-foreground" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'hsl(var(--card))',
                      border: '1px solid hsl(var(--border))',
                      borderRadius: '8px'
                    }}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="value" 
                    stroke="#3b82f6" 
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          );
        
        case 'pie':
          return (
            <div className="my-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data}
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  >
                    {data.map((entry: any, index: number) => (
                      <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'hsl(var(--card))',
                      border: '1px solid hsl(var(--border))',
                      borderRadius: '8px'
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          );
        
        default:
          return null;
      }
    } catch (error) {
      console.error('Erro ao renderizar gráfico:', error);
      return <div className="text-destructive text-sm">Erro ao carregar gráfico</div>;
    }
  };

  // Se não houver gráficos, renderizar apenas markdown
  if (!chartRegex.test(content)) {
    return (
      <div className="text-sm leading-relaxed prose prose-sm dark:prose-invert max-w-none">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            h1: ({ children }) => <h1 className="text-lg font-bold mb-2 text-foreground">{children}</h1>,
            h2: ({ children }) => <h2 className="text-base font-semibold mb-2 text-foreground">{children}</h2>,
            h3: ({ children }) => <h3 className="text-sm font-semibold mb-1 text-foreground">{children}</h3>,
            p: ({ children }) => <p className="mb-2 text-foreground">{children}</p>,
            ul: ({ children }) => <ul className="list-disc pl-4 mb-2 text-foreground">{children}</ul>,
            ol: ({ children }) => <ol className="list-decimal pl-4 mb-2 text-foreground">{children}</ol>,
            li: ({ children }) => <li className="mb-1">{children}</li>,
            code: ({ children, className }) => {
              const isInline = !className;
              return isInline ? (
                <code className="bg-muted px-1 py-0.5 rounded text-xs font-mono text-foreground">
                  {children}
                </code>
              ) : (
                <pre className="bg-muted p-3 rounded-lg overflow-x-auto mb-2">
                  <code className="text-xs font-mono text-foreground">{children}</code>
                </pre>
              );
            },
            blockquote: ({ children }) => (
              <blockquote className="border-l-4 border-primary pl-3 italic text-muted-foreground mb-2">
                {children}
              </blockquote>
            ),
            table: ({ children }) => (
              <div className="overflow-x-auto mb-2">
                <table className="min-w-full border border-border">{children}</table>
              </div>
            ),
            th: ({ children }) => (
              <th className="border border-border px-2 py-1 bg-muted font-semibold text-xs text-foreground">
                {children}
              </th>
            ),
            td: ({ children }) => (
              <td className="border border-border px-2 py-1 text-xs text-foreground">
                {children}
              </td>
            ),
          }}
        >
          {content}
        </ReactMarkdown>
      </div>
    );
  }

  // Renderizar conteúdo com gráficos
  return (
    <div className="text-sm leading-relaxed">
      {parts.map((part, index) => {
        // Se o índice for ímpar e o próximo item for um tipo de gráfico
        if (index % 3 === 1) {
          const chartType = part;
          const chartData = parts[index + 1];
          return (
            <div key={index}>
              {renderChart(chartType, chartData)}
            </div>
          );
        }
        // Se for texto normal (não dados de gráfico)
        if (index % 3 === 0) {
          return (
            <div key={index} className="prose prose-sm dark:prose-invert max-w-none">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  h1: ({ children }) => <h1 className="text-lg font-bold mb-2 text-foreground">{children}</h1>,
                  h2: ({ children }) => <h2 className="text-base font-semibold mb-2 text-foreground">{children}</h2>,
                  h3: ({ children }) => <h3 className="text-sm font-semibold mb-1 text-foreground">{children}</h3>,
                  p: ({ children }) => <p className="mb-2 text-foreground">{children}</p>,
                  ul: ({ children }) => <ul className="list-disc pl-4 mb-2 text-foreground">{children}</ul>,
                  ol: ({ children }) => <ol className="list-decimal pl-4 mb-2 text-foreground">{children}</ol>,
                  li: ({ children }) => <li className="mb-1">{children}</li>,
                  strong: ({ children }) => <strong className="font-semibold text-foreground">{children}</strong>,
                  em: ({ children }) => <em className="italic text-foreground">{children}</em>,
                }}
              >
                {part}
              </ReactMarkdown>
            </div>
          );
        }
        return null;
      })}
    </div>
  );
};

export default MessageContent;