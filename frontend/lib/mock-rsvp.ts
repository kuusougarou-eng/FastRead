export type RSVPFlag =
  | "number"
  | "date"
  | "money"
  | "percent"
  | "deadline"
  | "risk"
  | "condition"
  | "negation"
  | "contrast"
  | "important";

export type RSVPSegment = {
  index: number;
  text: string;
  ms: number;
  importance: number;
  flags: RSVPFlag[];
};

export type RSVPDocument = {
  document_id: string;
  title: string;
  source_type: "text" | "url" | "pdf" | "markdown";
  mode: "shower";
  estimated_seconds: number;
  segments: RSVPSegment[];
  quiz: unknown[];
};

export const mockRSVPDocument: RSVPDocument = {
  document_id: "demo-reading-shower",
  title: "Reading Shower MVP企画メモ",
  source_type: "markdown",
  mode: "shower",
  estimated_seconds: 12,
  segments: [
    { index: 0, text: "AI時代の未読処理ツール", ms: 1040, importance: 2, flags: ["important"] },
    { index: 1, text: "読むべき文書を、浴びる", ms: 1010, importance: 2, flags: ["important"] },
    { index: 2, text: "URL、PDF、Text、Markdownを投入", ms: 1375, importance: 1, flags: [] },
    { index: 3, text: "数秒から数十秒で", ms: 1225, importance: 2, flags: ["number"] },
    { index: 4, text: "RSVP向けストリームへ変換", ms: 1295, importance: 2, flags: ["important"] },
    { index: 5, text: "数字、期限、否定、リスクでは", ms: 1600, importance: 3, flags: ["number", "deadline", "negation", "risk"] },
    { index: 6, text: "自動的に速度を落とす", ms: 1240, importance: 2, flags: ["important"] },
    { index: 7, text: "深く理解するためではなく", ms: 1330, importance: 2, flags: ["negation"] },
    { index: 8, text: "未読から接触済みへ移行する", ms: 1380, importance: 3, flags: ["important"] }
  ],
  quiz: []
};
