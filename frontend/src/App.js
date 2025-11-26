import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import Plot from 'react-plotly.js';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([
    {
      type: 'bot',
      text: "Hello! I'm your Sales Forecasting Assistant. I can help you analyze sales data, generate forecasts, and answer questions about performance. Try asking me:\n\n• What are the total sales this year?\n• Show me forecast for next 6 months\n• Who is the top performing sales rep?\n• Which region has the highest revenue?\n• Show me seasonal trends\n• What will be the revenue for next year?",
      timestamp: new Date()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      type: 'user',
      text: inputMessage,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        message: inputMessage,
        conversation_history: messages
      });

      const botMessage = {
        type: 'bot',
        text: response.data.response,
        visualization: response.data.visualization,
        data: response.data.data,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        type: 'bot',
        text: `Sorry, I encountered an error: ${error.response?.data?.detail || error.message}. Please make sure the backend server is running.`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const suggestedQueries = [
    "What are the total sales this year?",
    "Show me forecast for next 6 months",
    "Who is the top performing sales rep?",
    "Which region has the highest revenue?",
    "Show me seasonal trends",
    "What's the best selling product?"
  ];

  const handleSuggestedQuery = (query) => {
    setInputMessage(query);
  };

  return (
    <div className="App">
      <header className="app-header">
        <div className="header-content">
          <h1>📊 Sales Forecasting Chatbot</h1>
          <p>Powered by AI - Ask me anything about your sales data</p>
        </div>
      </header>

      <div className="chat-container">
        <div className="messages-container">
          {messages.map((message, index) => (
            <div key={index} className={`message ${message.type}-message`}>
              <div className="message-avatar">
                {message.type === 'bot' ? '🤖' : '👤'}
              </div>
              <div className="message-content">
                <div className="message-text">{message.text}</div>

                {message.visualization && (
                  <div className="message-visualization">
                    <Plot
                      data={message.visualization.data}
                      layout={{
                        ...message.visualization.layout,
                        autosize: true,
                        margin: { l: 50, r: 50, t: 50, b: 50 }
                      }}
                      config={{ responsive: true }}
                      style={{ width: '100%', height: '100%' }}
                      useResizeHandler={true}
                    />
                  </div>
                )}

                {message.data && typeof message.data === 'object' && (
                  <div className="message-data">
                    <details>
                      <summary>View detailed data</summary>
                      <pre>{JSON.stringify(message.data, null, 2)}</pre>
                    </details>
                  </div>
                )}

                <div className="message-timestamp">
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="message bot-message">
              <div className="message-avatar">🤖</div>
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        <div className="suggested-queries">
          <p>Suggested queries:</p>
          <div className="query-chips">
            {suggestedQueries.map((query, index) => (
              <button
                key={index}
                className="query-chip"
                onClick={() => handleSuggestedQuery(query)}
              >
                {query}
              </button>
            ))}
          </div>
        </div>

        <div className="input-container">
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me about sales, forecasts, trends..."
            rows="1"
            disabled={isLoading}
          />
          <button
            onClick={sendMessage}
            disabled={!inputMessage.trim() || isLoading}
            className="send-button"
          >
            {isLoading ? '⏳' : '🚀'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
