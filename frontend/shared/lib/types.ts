export type AIProvider = "mock" | "gemini" | "openai";

export interface UserProfile {
  id: number;
  name: string;
  email: string | null;
  provider: string;
  is_demo: boolean;
}

export interface PageSummary {
  id: number;
  platform: string;
  external_page_id: string;
  name: string;
  category: string | null;
  followers: number;
  followers_change: number;
  reach: number;
  reach_change: number;
  engagement: number;
  engagement_change: number;
  new_posts_count: number;
  new_posts_change: number;
  last_sync_at: string | null;
}

export interface AlertInfo {
  id: number | null;
  code: string;
  type: "warning" | "danger" | "info";
  title: string;
  message: string;
  metric: string;
}

export interface PostInfo {
  id: number;
  external_post_id: string;
  message: string | null;
  created_time: string | null;
  is_published: boolean;
  full_picture: string | null;
  reactions_count: number;
  comments_count: number;
  shares_count: number;
  total_interactions: number;
  rating_label: string;
  rating_status: "excellent" | "moderate" | "poor" | "recent";
  ai_observations: string | null;
}

export interface DashboardData {
  page: PageSummary;
  alerts: AlertInfo[];
  posts: PostInfo[];
}

export interface AIReport {
  id: number;
  page_id: number;
  provider: AIProvider;
  executive_summary: string;
  key_findings: string[];
  recommendations: string[];
  created_at: string;
}

export interface SyncPagesResponse {
  synced_pages: number;
  synced_posts: number;
  alerts_generated: number;
  pages: PageSummary[];
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}
