import React from "react";
import { motion } from "framer-motion";
import { FiSettings, FiHelpCircle } from "react-icons/fi";

export const Header = ({ onSettings, onHelp }) => {
  return (
    <motion.header
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="border-b border-gray-700/30 backdrop-blur-xl bg-gradient-to-r from-dark-800/50 to-dark-900/50"
    >
      <div className="flex items-center justify-between px-6 py-4">
        <div>
          <h2 className="text-lg font-semibold text-white">
            Bahria University AI
          </h2>
          <p className="text-xs text-gray-400">
            Your Personal Academic Assistant
          </p>
        </div>

        <div className="flex items-center gap-3">
          <motion.button
            onClick={onHelp}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="p-2 rounded-lg hover:bg-dark-700 transition-colors text-gray-400 hover:text-white"
            title="Help"
          >
            <FiHelpCircle size={20} />
          </motion.button>
          <motion.button
            onClick={onSettings}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="p-2 rounded-lg hover:bg-dark-700 transition-colors text-gray-400 hover:text-white"
            title="Settings"
          >
            <FiSettings size={20} />
          </motion.button>
        </div>
      </div>
    </motion.header>
  );
};
