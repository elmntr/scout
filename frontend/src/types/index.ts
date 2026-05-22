export interface EmailListResponse {
  items: Email[];
  next_cursor?: string;
}

export interface User {
  user_id: string;
  email: string;
  account_count: number;
}

export interface Account {
  account_id: string;
  gmail_email: string;
  display_name: string;
  color: string;
  scan_interval_min: number;
  paused: boolean;
  last_scanned_at?: string;
  label_prefix: string;
}

export type Category = 'work' | 'finance' | 'social' | 'promo' | 'spam' | 'urgent' | 'other';

export interface Email {
  id: string;
  thread_id: string;
  subject: string;
  sender_name: string;
  sender_email: string;
  received_at: string;
  snippet: string;
  body_preview: string;
  category: Category;
  priority_score: number;
  tags: string[];
  ai_reasoning: string;
  labels_applied: string[];
  is_read: boolean;
  alert_sent: boolean;
  processed_at: string;
  account_id?: string;
}

export interface Rule {
  rule_id: string;
  condition: 'sender_contains' | 'subject_contains' | 'body_contains';
  value: string;
  action: 'override_category' | 'boost_score' | 'reduce_score';
  parameter: string | number;
  enabled: boolean;
  order: number;
  created_at: string;
}

export interface ScanLog {
  log_id: string;
  started_at: string;
  ended_at?: string;
  emails_found: number;
  emails_new: number;
  emails_skipped: number;
  alerts_sent: number;
  errors: string[];
  trigger: 'scheduled' | 'manual';
  duration_seconds?: number;
}

export interface Settings {
  alerts_enabled: boolean;
  alert_threshold: number;
  scan_interval_min: number;
  bot_paused: boolean;
}

export interface BotStatus {
  account_id: string;
  email: string;
  last_scanned_at?: string;
  next_scan_at?: string;
  paused: boolean;
}
