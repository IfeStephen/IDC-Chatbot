import React from 'react';

interface ChatMessageProps {
  message: string;
  isUser: boolean;
  timestamp: Date;
}

export default function ChatMessage({ 
  message, 
  isUser, 
  timestamp 
}: ChatMessageProps) {

  // 🧠 Extract <think> sections if AI
  let thoughtPart = '';
  let visiblePart = message;

  if (!isUser) {
    const thinkMatch = message.match(/<think>([\s\S]*?)<\/think>/i);
    if (thinkMatch) {
      thoughtPart = thinkMatch[1].trim();
      visiblePart = message.replace(thinkMatch[0], '').trim();
    }
  }

  // ✨ Format visible message (support for **bold** and newlines)
  const formattedMessage = visiblePart
    .split('\n')
    .map((line, i) => (
      <p key={i} style={{ margin: '0 0 8px 0' }}>
        {line.split(/(\*\*.*?\*\*)/).map((chunk, j) => {
          if (chunk.startsWith('**') && chunk.endsWith('**')) {
            return (
              <strong key={j} style={{ color: '#222' }}>
                {chunk.replace(/\*\*/g, '')}
              </strong>
            );
          }
          return chunk;
        })}
      </p>
    ));

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'flex-start',
        marginBottom: '32px',
        gap: '16px',
      }}
    >
      {/* 🧍 Avatar */}
      <div
        style={{
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: isUser
            ? 'linear-gradient(135deg, #4299e1, #3182ce)'
            : 'linear-gradient(135deg, #ff7b7b, #e63946)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '18px',
          color: 'white',
          flexShrink: 0,
          boxShadow: '0 0 10px rgba(0,0,0,0.2)',
        }}
      >
        {isUser ? '👤' : '🩺'}
      </div>

      {/* 💬 Message Container */}
      <div style={{ flex: 1, minWidth: 0 }}>
        
        {/* Thought bubble (gray and subtle) */}
        {!isUser && thoughtPart && (
          <div
            style={{
              backgroundColor: 'rgba(255,255,255,0.08)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
              padding: '12px 16px',
              marginBottom: '10px',
              color: '#cbd5e0',
              fontSize: '14px',
              fontStyle: 'italic',
              lineHeight: 1.5,
              whiteSpace: 'pre-wrap',
            }}
          >
            <strong style={{ color: '#90cdf4' }}>🤔 Thought:</strong> {thoughtPart}
          </div>
        )}

        {/* Main AI/User Message */}
        <div
          style={{
            background: isUser
              ? 'linear-gradient(135deg, #3182ce, #2b6cb0)'
              : 'linear-gradient(135deg, #f7fafc, #edf2f7)',
            color: isUser ? 'white' : '#1a202c',
            fontSize: '16px',
            lineHeight: 1.8,
            borderRadius: '14px',
            padding: '16px 20px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
            whiteSpace: 'pre-wrap',
          }}
        >
          {formattedMessage}
        </div>

        {/* Footer (timestamp + label) */}
        <div
          style={{
            marginTop: '8px',
            fontSize: '12px',
            color: '#a0aec0',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}
        >
          <span>{timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
          {!isUser && (
            <>
              <span>•</span>
              <span>Medical AI Assistant</span>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
