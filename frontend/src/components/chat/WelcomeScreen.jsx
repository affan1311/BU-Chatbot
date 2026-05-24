import React from "react";
import { motion } from "framer-motion";
import { FiArrowRight } from "react-icons/fi";
import { suggestedPrompts } from "../../utils/helpers";

export const WelcomeScreen = ({ onSelectPrompt }) => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.3,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.5 },
    },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="flex flex-col items-center justify-center min-h-[60vh] px-4"
    >
      {/* Main Heading */}
      <motion.div variants={itemVariants} className="text-center mb-12">
        <h1 className="text-5xl md:text-6xl font-bold bg-gradient-to-r from-accent-cyan via-accent-blue to-accent-purple bg-clip-text text-transparent mb-4">
          Bahria University
        </h1>
        <p className="text-2xl md:text-3xl text-gray-300 mb-3">AI Assistant</p>
        <p className="text-lg text-gray-400 max-w-2xl mx-auto">
          Ask anything about admissions, fee structure, courses, facilities, and
          more. Your personal guide to Bahria University.
        </p>
      </motion.div>

      {/* Suggested Prompts */}
      <motion.div
        variants={itemVariants}
        className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-3"
      >
        {suggestedPrompts.slice(0, 4).map((prompt, index) => (
          <motion.button
            key={index}
            onClick={() => onSelectPrompt(prompt)}
            whileHover={{ scale: 1.02, y: -5 }}
            whileTap={{ scale: 0.98 }}
            className="group relative p-4 rounded-xl text-left transition-all duration-300"
          >
            {/* Background gradient */}
            <div className="absolute inset-0 bg-gradient-to-r from-accent-cyan/10 to-accent-blue/10 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />

            {/* Border */}
            <div className="absolute inset-0 rounded-xl border border-gray-700/50 group-hover:border-accent-cyan/50 transition-colors duration-300" />

            {/* Content */}
            <div className="relative flex items-start justify-between">
              <p className="text-sm text-gray-300 group-hover:text-white transition-colors duration-300 flex-1">
                {prompt}
              </p>
              <FiArrowRight className="mt-1 ml-2 text-accent-cyan opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex-shrink-0" />
            </div>
          </motion.button>
        ))}
      </motion.div>

      {/* Footer Info */}
      <motion.div
        variants={itemVariants}
        className="mt-12 text-center text-xs text-gray-500"
      >
        <p>Powered by advanced RAG technology</p>
        <p className="mt-1">Get accurate, instant answers to your queries</p>
      </motion.div>
    </motion.div>
  );
};
