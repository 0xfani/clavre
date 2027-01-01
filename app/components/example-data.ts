export const repositoryUrl = process.env.NEXT_PUBLIC_CLAVRE_REPO;

export type PaperVersionId = "v1" | "v2";

export type PaperVersion = {
  id: PaperVersionId;
  label: string;
  table: string;
  xlnet: string;
  roberta: string;
  margin: string;
  sourceLabel: string;
  sourceUrl: string;
};

export const paperVersions: Record<PaperVersionId, PaperVersion> = {
  v1: {
    id: "v1",
    label: "v1",
    table: "Table 4",
    xlnet: "89.8",
    roberta: "90.2",
    margin: "−0.4 pp",
    sourceLabel: "XLNet v1 · Table 4",
    sourceUrl: "https://arxiv.org/pdf/1906.08237v1#page=10",
  },
  v2: {
    id: "v2",
    label: "v2",
    table: "Table 5",
    xlnet: "90.8",
    roberta: "90.2",
    margin: "+0.6 pp",
    sourceLabel: "XLNet v2 · Table 5",
    sourceUrl: "https://arxiv.org/pdf/1906.08237v2#page=8",
  },
};

export const paperVersionOrder: PaperVersionId[] = ["v1", "v2"];

export const robertaSource = {
  label: "RoBERTa v1 · Table 5",
  url: "https://arxiv.org/pdf/1907.11692v1#page=8",
};

export const setupCommand = "git clone https://github.com/0xfani/clavre.git\ncd clavre/backend\npy -3.14 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\nhermes mcp add clavre --command \"$PWD\\.venv\\Scripts\\python.exe\" --args \"$PWD\\run_clavre.py\"";
export const unixCommand = "git clone https://github.com/0xfani/clavre.git\ncd clavre/backend\npython3.14 -m venv .venv\n.venv/bin/python -m pip install -r requirements.txt\nhermes mcp add clavre --command \"$PWD/.venv/bin/python\" --args \"$PWD/run_clavre.py\"";
export const samplePrompt = "Use clavre_verify with example xlnet-mnli-m and note_id demo-xlnet.md. Compare XLNet v1 and v2 with RoBERTa v1. Show both margins and source tables. Does the original claim still hold?";

export const docsNavigation = [
  {
    label: "Get started",
    items: [
      { id: "connect-clavre", label: "Connect to Hermes" },
      { id: "check-a-claim", label: "First verification" },
    ],
  },
  {
    label: "Using Clavre",
    items: [
      { id: "monitor-a-note", label: "Monitor a note" },
      { id: "review-changes", label: "Review changes" },
      { id: "troubleshooting", label: "Troubleshooting" },
    ],
  },
];

export const docsTableOfContents = [
  { id: "before-you-start", label: "Before you start" },
  { id: "add-the-server", label: "Add the server" },
  { id: "check-a-claim", label: "Check a claim" },
  { id: "monitor-a-note", label: "Monitor a note" },
  { id: "review-changes", label: "Review changes" },
  { id: "troubleshooting", label: "Troubleshooting" },
];

export const docsTrackingSections = [
  "connect-clavre",
  ...docsTableOfContents.map((section) => section.id),
];
