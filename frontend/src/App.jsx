import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiX, FiInfo, FiCopy } from "react-icons/fi";
import { Sidebar } from "./components/layout/Sidebar";
import { Header } from "./components/layout/Header";
import { ChatWindow } from "./components/chat/ChatWindow";
import { ChatInput } from "./components/chat/ChatInput";
import { useChat, useChatList } from "./hooks/useChat";
import { copyToClipboard } from "./utils/helpers";
import "./index.css";

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [toasts, setToasts] = useState([]);
  const [settingsOpen, setSettingsOpen] = useState(false);

  const chat = useChat();
  const chatList = useChatList();

  // Load chat history on mount
  useEffect(() => {
    chatList.fetchChats();
  }, []);

  // Close sidebar on mobile when selecting a chat
  useEffect(() => {
    if (window.innerWidth < 1024) {
      setSidebarOpen(false);
    }
  }, [chat.sessionId]);

  const handleSendMessage = async (message) => {
    await chat.sendMessage(message);
    await chatList.fetchChats();
  };

  const handleSelectPrompt = (prompt) => {
    handleSendMessage(prompt);
  };

  const handleNewChat = async () => {
    await chat.startNewChat();
    await chatList.fetchChats();
  };

  const handleSelectChat = async (chatId) => {
    await chat.loadChatHistory(chatId);
  };

  const handleDeleteChat = async (chatId) => {
    await chatList.deleteChat(chatId);
    if (chat.sessionId === chatId) {
      chat.startNewChat();
    }
  };

  const addToast = (message, type = "info") => {
    const id = Date.now();
    setToasts((prev) => [...prev, { id, message, type }]);
  };

  useEffect(() => {
    if (chat.error) {
      addToast(chat.error, "error");
    }
  }, [chat.error]);

  useEffect(() => {
    if (chatList.error) {
      addToast(chatList.error, "error");
    }
  }, [chatList.error]);

  const handleSettings = () => {
    setSettingsOpen(true);
  };

  const handleHelp = () => {
    addToast(
      "Use New Chat to start a fresh session, then ask a question.",
      "info"
    );
  };

  const backendBaseUrl =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

  const copyBackendUrl = async () => {
    const ok = await copyToClipboard(backendBaseUrl);
    addToast(
      ok ? "Backend URL copied" : "Could not copy backend URL",
      ok ? "success" : "error"
    );
  };

  return (
    <div className="flex h-screen bg-dark-900 text-white overflow-hidden">
      {/* Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
        chats={chatList.chats}
        onNewChat={handleNewChat}
        onSelectChat={handleSelectChat}
        onDeleteChat={handleDeleteChat}
        currentSessionId={chat.sessionId}
        isLoading={chatList.isLoading}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <Header onSettings={handleSettings} onHelp={handleHelp} />

        {/* Chat Area */}
        <ChatWindow
          messages={chat.messages}
          isLoading={chat.isLoading}
          messagesEndRef={chat.messagesEndRef}
          onSelectPrompt={handleSelectPrompt}
          sessionId={chat.sessionId}
        />

        {(chat.error || chatList.error) && (
          <div className="mx-4 mb-3 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200">
            {chat.error || chatList.error}
          </div>
        )}

        {/* Chat Input */}
        <ChatInput
          onSendMessage={handleSendMessage}
          isLoading={chat.isLoading}
          disabled={false}
        />
      </div>

      {/* Toast Notifications */}
      <div className="fixed bottom-4 right-4 z-50 space-y-2">
        <AnimatePresence>
          {toasts.map((toast) => (
            <motion.div
              key={toast.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 20 }}
              className={`p-4 rounded-lg text-white ${
                toast.type === "error"
                  ? "bg-red-600/80"
                  : toast.type === "success"
                  ? "bg-green-600/80"
                  : "bg-blue-600/80"
              }`}
            >
              {toast.message}
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      <AnimatePresence>
        {settingsOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center px-4"
            onClick={() => setSettingsOpen(false)}
          >
            <motion.div
              initial={{ scale: 0.96, y: 10 }}
              animate={{ scale: 1, y: 0 }}
              exit={{ scale: 0.96, y: 10 }}
              onClick={(e) => e.stopPropagation()}
              className="w-full max-w-md rounded-2xl border border-gray-700/50 bg-dark-900 p-5 text-white shadow-2xl"
            >
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                  <FiInfo />
                  <h3 className="text-lg font-semibold">Settings</h3>
                </div>
                <button
                  onClick={() => setSettingsOpen(false)}
                  className="text-gray-400 hover:text-white"
                >
                  <FiX />
                </button>
              </div>

              <div className="space-y-3 text-sm text-gray-300">
                <p>
                  Backend API:{" "}
                  <span className="text-white">{backendBaseUrl}</span>
                </p>
                <p>Chat sessions are stored in memory for this session.</p>
                <p>Use Chroma DB for PDF/text retrieval.</p>
              </div>

              <div className="mt-5 flex items-center justify-end gap-3">
                <button
                  onClick={copyBackendUrl}
                  className="inline-flex items-center gap-2 rounded-lg border border-gray-700 px-3 py-2 text-sm text-gray-200 hover:bg-gray-800"
                >
                  <FiCopy /> Copy API URL
                </button>
                <button
                  onClick={() => setSettingsOpen(false)}
                  className="rounded-lg bg-accent-cyan px-4 py-2 text-sm font-medium text-dark-900 hover:opacity-90"
                >
                  Close
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
