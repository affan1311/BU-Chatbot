import React from "react";
import { motion } from "framer-motion";
import { MessageBubble } from "./MessageBubble";
import { WelcomeScreen } from "./WelcomeScreen";
import { Loader } from "../common/Loader";

export const ChatWindow = ({
  messages,
  isLoading,
  messagesEndRef,
  onSelectPrompt,
  sessionId,
}) => {
  const hasMessages = messages.length > 0;

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
      className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent"
    >
      {/* Messages */}
      {hasMessages ? (
        <div className="max-w-4xl mx-auto px-4 py-8">
          {messages.map((message) => (
            <MessageBubble
              key={message.id}
              message={message}
              isLoading={false}
            />
          ))}

          {/* Loading indicator */}
          {isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex gap-3 mb-4"
            >
              <div className="flex-shrink-0">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-cyan to-accent-blue flex items-center justify-center">
                  <span className="text-xs font-bold text-white">AI</span>
                </div>
              </div>
              <div className="mt-2">
                <Loader />
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>
      ) : (
        <WelcomeScreen onSelectPrompt={onSelectPrompt} />
      )}
    </motion.div>
  );
};
