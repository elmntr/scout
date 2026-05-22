import React from 'react';
import type { Email } from '../../types';

interface EmailRowProps {
  email: Email;
  onClick: (email: Email) => void;
}

const PriorityDot = ({ score }: { score: number }) => {
  const color = score >= 85 ? 'bg-red-500' : score >= 60 ? 'bg-amber-500' : 'bg-gray-400';
  return <div className={`w-2 h-2 rounded-full ${color}`}></div>;
};

const EmailRow: React.FC<EmailRowProps> = ({ email, onClick }) => {
  return (
    <div 
      className="flex items-center gap-4 p-4 border-b border-gray-100 hover:bg-gray-50 cursor-pointer"
      onClick={() => onClick(email)}
    >
      <PriorityDot score={email.priority_score} />
      <div className="flex-1 min-w-0">
        <div className="flex justify-between items-center">
            <span className={`text-sm ${email.is_read ? 'font-normal' : 'font-bold'}`}>{email.sender_name}</span>
            <span className="text-xs text-gray-400">{new Date(email.received_at).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
        </div>
        <div className={`text-sm truncate ${email.is_read ? 'font-normal' : 'font-bold'}`}>{email.subject}</div>
        <div className="text-xs text-gray-500 truncate">{email.snippet}</div>
      </div>
      <div className="flex gap-2">
        <span className="text-[10px] px-2 py-1 rounded bg-gray-100 text-gray-600 uppercase">{email.category}</span>
        <span className="text-[10px] px-2 py-1 rounded bg-orange-100 text-[#FF5C2E] font-mono">{email.priority_score}</span>
      </div>
    </div>
  );
};

export default EmailRow;
