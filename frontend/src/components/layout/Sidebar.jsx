import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiPlus, FiMenu, FiX, FiTrash2 } from "react-icons/fi";
import { truncateText } from "../../utils/helpers";
import clsx from "clsx";

export const Sidebar = ({
  isOpen,
  onToggle,
  chats,
  onNewChat,
  onSelectChat,
  onDeleteChat,
  currentSessionId,
  isLoading,
}) => {
  const [hoveredChatId, setHoveredChatId] = useState(null);

  const sidebarVariants = {
    open: {
      x: 0,
      opacity: 1,
      transition: { duration: 0.3 },
    },
    closed: {
      x: "-100%",
      opacity: 0,
      transition: { duration: 0.3 },
    },
  };

  return (
    <>
      {/* Mobile Menu Button */}
      <motion.button
        onClick={onToggle}
        className="lg:hidden fixed top-4 left-4 z-50 p-2 rounded-lg bg-dark-700 hover:bg-dark-600 transition-colors"
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
      >
        {isOpen ? <FiX size={20} /> : <FiMenu size={20} />}
      </motion.button>

      {/* Backdrop */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onToggle}
            className="lg:hidden fixed inset-0 bg-black/50 z-30"
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <motion.aside
        variants={sidebarVariants}
        initial="closed"
        animate={isOpen ? "open" : "closed"}
        className={clsx(
          "fixed lg:static top-0 left-0 h-screen w-64",
          "bg-gradient-to-b from-dark-800 to-dark-900",
          "border-r border-gray-700/30 backdrop-blur-xl",
          "flex flex-col z-40",
          "overflow-hidden"
        )}
      >
        {/* Logo Section */}
        <div className="p-6 border-b border-gray-700/30">
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="flex items-center gap-2"
          >
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-accent-cyan to-accent-blue flex items-center justify-center">
              <span className="text-sm font-bold">BU</span>
            </div>
            <div>
              <h1 className="text-lg font-bold text-white">Bahria AI</h1>
              <p className="text-xs text-gray-400">Assistant</p>
            </div>
          </motion.div>
        </div>

        {/* New Chat Button */}
        <motion.button
          onClick={onNewChat}
          disabled={isLoading}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className={clsx(
            "mx-4 mt-4 flex items-center justify-center gap-2",
            "px-4 py-3 rounded-lg",
            "bg-gradient-to-r from-accent-cyan/20 to-accent-blue/20",
            "border border-accent-cyan/50",
            "text-white text-sm font-medium",
            "hover:border-accent-cyan hover:bg-accent-cyan/30 transition-all",
            "disabled:opacity-50 disabled:cursor-not-allowed"
          )}
        >
          <FiPlus size={18} />
          <span>New Chat</span>
        </motion.button>

        {/* Chat History */}
        <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent mt-4 px-2">
          {isLoading ? (
            <div className="px-2 space-y-2">
              {[1, 2, 3].map((i) => (
                <motion.div
                  key={i}
                  className="h-10 bg-dark-700 rounded-lg"
                  animate={{ opacity: [0.5, 1, 0.5] }}
                  transition={{ duration: 1.5, repeat: Infinity }}
                />
              ))}
            </div>
          ) : chats.length > 0 ? (
            <div className="space-y-2">
              {chats.map((chat) => (
                <motion.div
                  key={chat.id}
                  onHoverStart={() => setHoveredChatId(chat.id)}
                  onHoverEnd={() => setHoveredChatId(null)}
                  whileHover={{ x: 4 }}
                  className={clsx(
                    "group relative p-3 rounded-lg cursor-pointer transition-all",
                    "hover:bg-dark-700/50",
                    currentSessionId === chat.id
                      ? "bg-gradient-to-r from-accent-cyan/20 to-accent-blue/20 border border-accent-cyan/30"
                      : "border border-transparent hover:border-gray-700/50"
                  )}
                  onClick={() => onSelectChat(chat.id)}
                >
                  <p className="text-sm text-gray-300 truncate">
                    {truncateText(chat.title, 30)}
                  </p>

                  {/* Delete Button */}
                  <AnimatePresence>
                    {hoveredChatId === chat.id && (
                      <motion.button
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={(e) => {
                          e.stopPropagation();
                          onDeleteChat(chat.id);
                        }}
                        className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 rounded-md hover:bg-red-600/30 text-gray-400 hover:text-red-400 transition-colors"
                      >
                        <FiTrash2 size={14} />
                      </motion.button>
                    )}
                  </AnimatePresence>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="px-4 py-8 text-center text-gray-500 text-sm">
              <p>No chats yet</p>
              <p className="text-xs mt-2">Start a new conversation</p>
            </div>
          )}
        </div>

        {/* User Profile Section */}
        <div className="p-4 border-t border-gray-700/30">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-accent-cyan to-accent-blue flex items-center justify-center flex-shrink-0">
              <span className="text-sm font-bold">BU</span>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-white">Student</p>
              <p className="text-xs text-gray-400">Bahria University</p>
            </div>
          </div>
        </div>
      </motion.aside>
    </>
  );
};
