import { useState, useCallback, useRef, useEffect } from "react";
import { chatService } from "../services/chatService";

// Hook for managing chat messages
export const useChat = () => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Scroll to bottom when new messages arrive
  const scrollToBottom = useCallback(() => {
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, 0);
  }, []);

  // Send a message
  const sendMessage = useCallback(
    async (content) => {
      if (!content.trim()) return;

      console.log(
        "useChat: sendMessage called with:",
        content,
        "sessionId:",
        sessionId
      );

      // Add user message immediately
      const userMessage = {
        id: Date.now(),
        content,
        role: "user",
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);
      setError(null);

      try {
        const response = await chatService.sendMessage(content, sessionId);

        console.log("useChat: received response:", response);

        // Add AI message
        const aiMessage = {
          id: Date.now() + 1,
          content:
            response.response ||
            response.answer ||
            "I received an empty response from the backend.",
          role: "assistant",
          timestamp: new Date().toISOString(),
        };

        setMessages((prev) => [...prev, aiMessage]);
        setSessionId(response.session_id);
        scrollToBottom();
      } catch (err) {
        setError(err.error || "Failed to send message");
        console.error("Error sending message:", err);
      } finally {
        setIsLoading(false);
      }
    },
    [sessionId, scrollToBottom]
  );

  // Start a new chat
  const startNewChat = useCallback(async () => {
    try {
      const newChat = await chatService.newChat();
      setSessionId(newChat.session_id || null);
    } catch (err) {
      setError(err.error || "Failed to create new chat");
      setSessionId(null);
    }
    setMessages([]);
    setError(null);
  }, []);

  // Load chat history
  const loadChatHistory = useCallback(
    async (cid) => {
      try {
        const chat = await chatService.getChat(cid);
        setMessages(
          chat.messages.map((msg, idx) => ({
            id: idx,
            content: msg.content,
            role: msg.role,
            timestamp: msg.timestamp,
          }))
        );
        setSessionId(cid);
        scrollToBottom();
      } catch (err) {
        setError(err.error || "Failed to load chat");
      }
    },
    [scrollToBottom]
  );

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  return {
    messages,
    isLoading,
    sessionId,
    error,
    sendMessage,
    startNewChat,
    loadChatHistory,
    messagesEndRef,
    setError,
  };
};

// Hook for managing chat list
export const useChatList = () => {
  const [chats, setChats] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch chat history
  const fetchChats = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await chatService.getChatHistory();
      setChats(data.chats || []);
    } catch (err) {
      setError(err.error || "Failed to fetch chats");
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Delete a chat
  const deleteChat = useCallback(async (chatId) => {
    try {
      await chatService.deleteChat(chatId);
      setChats((prev) => prev.filter((c) => c.id !== chatId));
    } catch (err) {
      setError(err.error || "Failed to delete chat");
    }
  }, []);

  return { chats, isLoading, error, fetchChats, deleteChat, setChats };
};
