import React from 'react';
import type { Email } from '../../types';
import EmailRow from './EmailRow';

interface EmailListProps {
  emails: Email[];
  onEmailClick: (email: Email) => void;
}

const EmailList: React.FC<EmailListProps> = ({ emails, onEmailClick }) => {
  return (
    <div className="bg-white border border-gray-100 rounded shadow-sm">
      {emails.map(email => (
        <EmailRow key={email.id} email={email} onClick={onEmailClick} />
      ))}
    </div>
  );
};

export default EmailList;
